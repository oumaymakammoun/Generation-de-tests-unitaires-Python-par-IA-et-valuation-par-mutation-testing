"""Schémas Pydantic pour valider les sorties JSON du LLM et le contrat de fichiers."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class GeneratedTest(BaseModel):
    """Un test unitaire pytest généré par le LLM."""

    name: str = Field(
        ...,
        description="Nom de la fonction de test (doit commencer par 'test_').",
    )
    target_function: str = Field(
        ...,
        description="Nom de la fonction ou méthode du module ciblée par ce test.",
    )
    objective: str = Field(
        ...,
        description="Courte description du comportement ou cas limite vérifié.",
    )
    code: str = Field(
        ...,
        description="Code Python complet de la fonction de test pytest (sans balises markdown).",
    )

    @field_validator("name")
    @classmethod
    def validate_test_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("test_"):
            raise ValueError("Le nom du test doit commencer par 'test_'.")
        if not cleaned.isidentifier():
            raise ValueError(f"'{cleaned}' n'est pas un identifiant Python valide.")
        return cleaned

    @field_validator("code")
    @classmethod
    def validate_python_syntax(cls, value: str) -> str:
        cleaned = value.strip()
        if "```" in cleaned:
            raise ValueError("Le champ 'code' ne doit pas contenir de balises markdown ```.")
        try:
            tree = ast.parse(cleaned)
        except SyntaxError as exc:
            raise ValueError(f"Syntaxe Python invalide dans le test : {exc}") from exc

        has_test_func = any(
            isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
            for node in tree.body
        )
        if not has_test_func:
            raise ValueError("Le code doit définir au moins une fonction 'def test_...'.")
        return cleaned


class GenerationSuiteResponse(BaseModel):
    """Réponse JSON attendue lors de la phase de génération initiale (G-v1 / G-v2)."""

    module_name: str = Field(..., description="Nom du module Python testé (ex: 'comptes').")
    imports: list[str] = Field(
        default_factory=list,
        description="Lignes d'import Python nécessaires en tête du fichier de test.",
    )
    tests: list[GeneratedTest] = Field(
        ...,
        min_length=1,
        description="Liste des tests unitaires générés.",
    )

    @field_validator("imports")
    @classmethod
    def validate_imports(cls, values: list[str]) -> list[str]:
        cleaned_imports: list[str] = []
        for imp in values:
            line = imp.strip()
            if not line:
                continue
            try:
                ast.parse(line)
            except SyntaxError as exc:
                raise ValueError(f"Import invalide '{line}': {exc}") from exc
            cleaned_imports.append(line)
        return cleaned_imports


class ReinforcementResponse(BaseModel):
    """Réponse JSON attendue lors de la phase de renforcement sur un mutant (R-v1)."""

    mutant_id: str = Field(..., description="Identifiant du mutant ciblé.")
    status: Literal["new_test", "equivalent"] = Field(
        ...,
        description="'new_test' si un test tueur est proposé, 'equivalent' si le mutant est équivalent.",
    )
    analysis: str = Field(
        ...,
        min_length=10,
        description="Explication de la survie du mutant ou justification de son équivalence.",
    )
    imports: list[str] = Field(
        default_factory=list,
        description="Imports supplémentaires éventuellement requis pour le nouveau test.",
    )
    test: Optional[GeneratedTest] = Field(
        default=None,
        description="Nouveau test ciblant le mutant (obligatoire si status == 'new_test').",
    )

    @model_validator(mode="after")
    def check_test_presence(self) -> "ReinforcementResponse":
        if self.status == "new_test" and self.test is None:
            raise ValueError("Le champ 'test' est obligatoire lorsque status == 'new_test'.")
        if self.status == "equivalent" and self.test is not None:
            raise ValueError("Le champ 'test' doit être null lorsque status == 'equivalent'.")
        return self


class MutantRecord(BaseModel):
    """Contrat d'entrée pour un mutant survivant dans survivants.json (produit par Membre B)."""

    module: str = Field(..., description="Chemin ou nom du module muté (ex: 'src/comptes.py').")
    mutant_id: str = Field(..., description="Identifiant unique du mutant mutmut.")
    diff: str = Field(..., description="Diff unifié entre le code original et le mutant.")
    function: Optional[str] = Field(default=None, description="Fonction concernée si connue.")
    line: Optional[int] = Field(default=None, description="Ligne mutée si connue.")


def export_json_schemas(output_path: Path) -> None:
    """Exporte les schémas JSON de génération et de renforcement dans un fichier."""
    payload = {
        "generation_response": GenerationSuiteResponse.model_json_schema(),
        "reinforcement_response": ReinforcementResponse.model_json_schema(),
        "mutant_record": MutantRecord.model_json_schema(),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    export_json_schemas(Path("prompts/schema.json"))
    print("Schémas JSON exportés dans prompts/schema.json")
