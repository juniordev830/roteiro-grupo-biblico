"""Build a deterministic source ZIP for private local validation."""
import argparse
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    ".github/workflows/testes.yml", "README.md", "CHANGELOG.md",
    "app.py", "relatorio_csv.py", "exemplo.json",
    "docs/ENGENHARIA_REVERSA.md", "docs/SPEC_SAIDA_TEXTO.md",
    "test_app.py", "test_csv_sem_descricoes.py", "test_horarios_reais.py",
    "test_json_size_limit.py", "test_resumo.py", "test_saida_csv.py",
    "test_saida_texto.py", "test_simular_minutos.py", "test_stdin.py",
    "test_validar_cli.py", "test_validation.py", "test_safe_input.py",
    "test_package.py", "tools/build_source_release.py",
)


def build(output: Path):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for name in sorted(FILES):
            path = ROOT / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Missing or linked source: {name}")
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes())
    with output.open("xb") as target:
        target.write(buffer.getbuffer())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        build(args.output)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Não foi possível criar o pacote: {error}\n")
