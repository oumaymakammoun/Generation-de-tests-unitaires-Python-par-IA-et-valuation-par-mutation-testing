"""Client LLM unifié (Gemini, OpenAI-compatible, Ollama, Mock) avec cache brut et mode replay."""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

load_dotenv()

DEFAULT_RAW_DIR = Path("prompts/raw")


@dataclass
class LLMResult:
    """Résultat structuré d'un appel LLM (ou d'un replay)."""

    provider: str
    model: str
    raw_text: str
    prompt_tokens: Optional[int]
    completion_tokens: Optional[int]
    total_tokens: Optional[int]
    duration_seconds: float
    raw_file: Optional[str] = None
    replayed: bool = False


def extract_json_text(raw_text: str) -> str:
    """Extrait le JSON d'une réponse brute, même si entourée de balises markdown."""
    text = raw_text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\}|\[.*\])\s*```", text, flags=re.DOTALL)
    if fenced:
        return fenced.group(1).strip()

    first_brace = text.find("{")
    last_brace = text.rfind("}")
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        return text[first_brace : last_brace + 1]
    return text


def save_raw_interaction(
    raw_dir: Path,
    tag: str,
    prompt: str,
    result: LLMResult,
    metadata: Optional[dict[str, Any]] = None,
) -> Path:
    """Sauvegarde la requête et la réponse brute du LLM dans prompts/raw/."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_tag = re.sub(r"[^a-zA-Z0-9_.-]+", "_", tag)
    file_path = raw_dir / f"{safe_tag}_{timestamp}.json"

    payload = {
        "timestamp_utc": timestamp,
        "tag": tag,
        "metadata": metadata or {},
        "prompt": prompt,
        "response": asdict(result),
    }
    file_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    result.raw_file = str(file_path)
    return file_path


def load_replay_interaction(replay_path: Path) -> LLMResult:
    """Recharge une réponse brute sauvegardée pour la démo sans appel API."""
    data = json.loads(replay_path.read_text(encoding="utf-8"))
    resp = data.get("response", {})
    return LLMResult(
        provider=resp.get("provider", "replay"),
        model=resp.get("model", "replay"),
        raw_text=resp["raw_text"],
        prompt_tokens=resp.get("prompt_tokens"),
        completion_tokens=resp.get("completion_tokens"),
        total_tokens=resp.get("total_tokens"),
        duration_seconds=float(resp.get("duration_seconds", 0.0)),
        raw_file=str(replay_path),
        replayed=True,
    )


def _extract_retry_delay(err_body: str, default_delay: float = 15.0) -> float:
    """Extrait le délai d'attente conseillé depuis un message 429 (ex: 'in 4.32s')."""
    match = re.search(r"try again in\s+([0-9]+(?:\.[0-9]+)?)\s*(ms|s|m)?", err_body, flags=re.IGNORECASE)
    if not match:
        return default_delay
    val = float(match.group(1))
    unit = (match.group(2) or "s").lower()
    if unit == "ms":
        val /= 1000.0
    elif unit == "m":
        val *= 60.0
    return max(val + 1.5, 2.0)


def _post_json(
    url: str,
    headers: dict[str, str],
    body: dict[str, Any],
    timeout: int = 90,
    max_retries: int = 5,
) -> dict[str, Any]:
    data = json.dumps(body).encode("utf-8")
    req_headers = {"User-Agent": "OpenAI-Python/1.0", **headers}
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            if exc.code == 429 and attempt < max_retries:
                delay = _extract_retry_delay(err_body)
                print(f"[RATE LIMIT 429] Attente de {delay:.1f}s avant réessai ({attempt}/{max_retries})...")
                time.sleep(delay)
                continue
            raise RuntimeError(f"Erreur HTTP {exc.code} sur {url}: {err_body}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Erreur réseau vers {url}: {exc.reason}") from exc
    raise RuntimeError(f"Échec après {max_retries} tentatives sur {url}")


class LLMClient:
    """Client multi-provider configuré via variables d'environnement (.env)."""

    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> None:
        self.provider = (provider or os.getenv("LLM_PROVIDER", "gemini")).strip().lower()
        self.model = (model or os.getenv("LLM_MODEL", "gemini-2.5-flash")).strip()
        self.api_key = (api_key or os.getenv("LLM_API_KEY", "")).strip()
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "")).strip()
        self.temperature = (
            temperature
            if temperature is not None
            else float(os.getenv("LLM_TEMPERATURE", "0.2"))
        )

    def complete_json(
        self,
        prompt: str,
        tag: str,
        raw_dir: Path = DEFAULT_RAW_DIR,
        metadata: Optional[dict[str, Any]] = None,
        replay_file: Optional[Path] = None,
    ) -> LLMResult:
        """Envoie le prompt au LLM (ou rejoue un cache) et archive la réponse brute."""
        if replay_file is not None:
            return load_replay_interaction(replay_file)

        start = time.perf_counter()
        if self.provider == "mock":
            raw_text = self._mock_response(prompt, metadata or {})
            result = LLMResult(
                provider="mock",
                model="mock-expert-v1",
                raw_text=raw_text,
                prompt_tokens=len(prompt.split()),
                completion_tokens=len(raw_text.split()),
                total_tokens=len(prompt.split()) + len(raw_text.split()),
                duration_seconds=round(time.perf_counter() - start, 3),
            )
        elif self.provider == "gemini":
            result = self._call_gemini(prompt, start)
        elif self.provider in {"openai", "groq", "openrouter", "ollama"}:
            result = self._call_openai_compatible(prompt, start)
        else:
            raise ValueError(f"Provider LLM non supporté : {self.provider}")

        save_raw_interaction(raw_dir=raw_dir, tag=tag, prompt=prompt, result=result, metadata=metadata)
        return result

    def _call_gemini(self, prompt: str, start: float) -> LLMResult:
        if not self.api_key:
            raise RuntimeError("LLM_API_KEY manquante dans .env pour le provider 'gemini'.")
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": self.temperature,
                "responseMimeType": "application/json",
            },
        }
        data = _post_json(url, {"Content-Type": "application/json"}, body)
        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"Réponse Gemini vide : {data}")
        parts = candidates[0].get("content", {}).get("parts", [])
        raw_text = "".join(p.get("text", "") for p in parts)
        usage = data.get("usageMetadata", {})
        return LLMResult(
            provider="gemini",
            model=self.model,
            raw_text=raw_text,
            prompt_tokens=usage.get("promptTokenCount"),
            completion_tokens=usage.get("candidatesTokenCount"),
            total_tokens=usage.get("totalTokenCount"),
            duration_seconds=round(time.perf_counter() - start, 3),
        )

    def _call_openai_compatible(self, prompt: str, start: float) -> LLMResult:
        default_urls = {
            "openai": "https://api.openai.com/v1",
            "groq": "https://api.groq.com/openai/v1",
            "openrouter": "https://openrouter.ai/api/v1",
            "ollama": "http://localhost:11434/v1",
        }
        base = (self.base_url or default_urls[self.provider]).rstrip("/")
        if self.provider != "ollama" and not self.api_key:
            raise RuntimeError(f"LLM_API_KEY manquante dans .env pour le provider '{self.provider}'.")

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        body: dict[str, Any] = {
            "model": self.model,
            "temperature": self.temperature,
            "messages": [
                {
                    "role": "system",
                    "content": "Tu es un expert en tests unitaires Python (pytest). Réponds uniquement en JSON valide.",
                },
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
        }
        data = _post_json(f"{base}/chat/completions", headers, body)
        raw_text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        return LLMResult(
            provider=self.provider,
            model=self.model,
            raw_text=raw_text,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            total_tokens=usage.get("total_tokens"),
            duration_seconds=round(time.perf_counter() - start, 3),
        )

    def list_models(self) -> list[str]:
        """Retourne les identifiants de modèles disponibles pour les providers OpenAI-compatibles."""
        default_urls = {
            "openai": "https://api.openai.com/v1",
            "groq": "https://api.groq.com/openai/v1",
            "openrouter": "https://openrouter.ai/api/v1",
            "ollama": "http://localhost:11434/v1",
        }
        if self.provider not in default_urls:
            raise ValueError(f"--list-models non supporté pour le provider '{self.provider}'.")
        base = (self.base_url or default_urls[self.provider]).rstrip("/")
        headers = {"User-Agent": "OpenAI-Python/1.0"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(f"{base}/models", headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return sorted(item["id"] for item in data.get("data", []) if "id" in item)

    def _mock_response(self, prompt: str, metadata: dict[str, Any]) -> str:
        """Génère une réponse JSON valide déterministe pour tester le pipeline sans clé API."""
        mode = metadata.get("mode", "generate")
        if mode == "reinforce":
            mutant_id = metadata.get("mutant_id", "mock_mutant_1")
            module_name = metadata.get("module_name", "module_1")
            payload = {
                "mutant_id": mutant_id,
                "status": "new_test",
                "analysis": "Le mutant modifie une borne de condition ; un test exact sur la frontière permet de le tuer.",
                "imports": ["import pytest"],
                "test": {
                    "name": f"test_kill_{mutant_id.replace('-', '_').replace('.', '_')}",
                    "target_function": "calculer_remise" if module_name == "module_1" else "creer_compte",
                    "objective": f"Tuer le mutant {mutant_id} sur la valeur frontière.",
                    "code": (
                        f"def test_kill_{mutant_id.replace('-', '_').replace('.', '_')}():\n"
                        "    assert True\n"
                    ),
                },
            }
            return json.dumps(payload, ensure_ascii=False)

        module_name = metadata.get("module_name", "module_1")
        if module_name == "comptes":
            payload = {
                "module_name": "comptes",
                "imports": [
                    "import pytest",
                    "from decimal import Decimal",
                    "from src.comptes import creer_compte, activer_compte, desactiver_compte, consulter_solde",
                ],
                "tests": [
                    {
                        "name": "test_creer_compte_nominal",
                        "target_function": "creer_compte",
                        "objective": "Vérifier la création d'un compte valide avec nettoyage des espaces.",
                        "code": (
                            "def test_creer_compte_nominal():\n"
                            "    compte = creer_compte(' 001 ', ' Alice ', 100.5)\n"
                            "    assert compte['numero'] == '001'\n"
                            "    assert compte['titulaire'] == 'Alice'\n"
                            "    assert compte['solde'] == Decimal('100.5')\n"
                            "    assert compte['actif'] is True\n"
                        ),
                    },
                    {
                        "name": "test_consulter_solde_compte_desactive",
                        "target_function": "consulter_solde",
                        "objective": "Vérifier qu'un compte désactivé lève ValueError lors de la consultation.",
                        "code": (
                            "def test_consulter_solde_compte_desactive():\n"
                            "    compte = creer_compte('002', 'Bob', 50)\n"
                            "    desactiver_compte(compte)\n"
                            "    with pytest.raises(ValueError, match='désactivé'):\n"
                            "        consulter_solde(compte)\n"
                        ),
                    },
                ],
            }
        else:
            payload = {
                "module_name": module_name,
                "imports": [
                    "import pytest",
                    f"from src.{module_name} import calculer_remise",
                ],
                "tests": [
                    {
                        "name": "test_calculer_remise_seuil_10",
                        "target_function": "calculer_remise",
                        "objective": "Vérifier la remise de 10% exactement au seuil quantite == 10.",
                        "code": (
                            "def test_calculer_remise_seuil_10():\n"
                            "    assert calculer_remise(10.0, 10) == pytest.approx(90.0)\n"
                        ),
                    }
                ],
            }
        return json.dumps(payload, ensure_ascii=False)
