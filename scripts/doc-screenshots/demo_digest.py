"""Build a demo digest EPUB for the documentation screenshots.

    python scripts/doc-screenshots/demo_digest.py <out.epub>

Runs the real EPUB builder on made-up stories, so the pictures show the actual
layout without fetching feeds, calling an AI backend or reprinting anyone's article.
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import settings_store  # noqa: E402
from config import use_settings  # noqa: E402
from edition_data import EditionMeta  # noqa: E402
from settings_store import Settings  # noqa: E402
from xhtml import slugify  # noqa: E402

DEMO_DATE = datetime(2026, 11, 24, 6, 50)
BODY = (
    "A primeira viagem sai pouco depois da meia-noite. Durante o teste, o ônibus "
    "circulará a cada meia hora e fará as mesmas paradas da linha convencional. "
    "Um operador acompanhará cada trajeto e poderá assumir a direção a qualquer momento.\n\n"
    "Sensores instalados no teto e nas laterais ajudam o veículo a reconhecer pedestres, "
    "ciclistas e carros parados. A equipe também vai registrar o consumo de energia e "
    "o tempo de recarga entre as viagens.\n\n"
    "Ao fim do piloto, a prefeitura vai publicar os resultados e ouvir os passageiros "
    "antes de decidir se amplia o serviço para outras linhas noturnas."
)


def story(
    title: str, source: str, summary: str, relevance: int, temas: list[str],
    tipo: str = "artigo-completo", content: str = "",
) -> dict:
    return {
        "title": title,
        "source": source,
        "url": f"https://example.com/{slugify(title)}",
        "published": "24 nov, 06:30",
        "summary": summary,
        "content": content,
        "relevance": relevance,
        "relevance_source": "demo",
        "tipo": tipo,
        "temas": temas,
    }


SECTIONS = {
    "Tecnologia": [
        story("Cidade testa ônibus elétricos sem motorista à noite",
              "Jornal Exemplo", "Piloto de seis meses cobre 12 km entre o centro e o aeroporto, com um operador a bordo.",
              92, ["tecnologia", "brasil"], content=BODY),
        story("Nova bateria de sódio promete carga completa em dez minutos",
              "Revista Modelo", "Laboratório divulga protótipo sem lítio; produção em escala ainda depende de testes de durabilidade.",
              81, ["tecnologia", "ciência"]),
        story("Aplicativo de leitura ganha modo offline para trens e metrô",
              "Portal Fictício", "Atualização baixa as edições do dia de madrugada e sincroniza as marcações depois.",
              64, ["tecnologia"], tipo="resumo"),
    ],
    "Economia": [
        story("Feiras de bairro passam a aceitar pagamento por aproximação",
              "Diário Demo", "Prefeitura distribui maquininhas a 300 feirantes; taxa fica zerada no primeiro ano.",
              77, ["economia", "brasil"]),
        story("Cooperativa de café do sul de Minas exporta direto para o Japão",
              "Gazeta de Teste", "Contrato de três anos elimina intermediários e paga prêmio por qualidade.",
              69, ["economia", "mundo"]),
        story("Aluguel de bicicletas cresce 40% em capitais no último ano",
              "Jornal Exemplo", "Levantamento aponta ciclovias novas e bicicletas elétricas como principais motivos.",
              55, ["economia"], tipo="resumo"),
    ],
    "Ciência": [
        story("Sonda registra gêiseres de gelo em lua de Saturno",
              "Revista Modelo", "Imagens de alta resolução mostram jatos de 200 km; equipe busca sinais de compostos orgânicos.",
              88, ["ciência", "mundo"]),
        story("Recife artificial atrai 60 espécies de peixes em dois anos",
              "Portal Fictício", "Estruturas de concreto poroso no litoral nordestino viram berçário para espécies locais.",
              72, ["ciência", "clima"]),
    ],
}

GLOBAL_COVER = {
    "headline": SECTIONS["Tecnologia"][0]["title"],
}


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "demo.epub")
    with TemporaryDirectory() as scratch, patch.object(settings_store, "DB_PATH", Path(scratch) / "demo.db"):
        # The EPUB builder's imports load the enabled topic tags from SQLite.
        from epub import generate_epub

        with use_settings(Settings()):
            generate_epub(SECTIONS, {}, GLOBAL_COVER, out, meta=EditionMeta(now=DEMO_DATE))
    print(out)


if __name__ == "__main__":
    main()
