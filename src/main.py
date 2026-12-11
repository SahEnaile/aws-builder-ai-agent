
import argparse
from pathlib import Path

from .agent import draft_comment

from .browser import (
    HOME,
    article_url,
    article_key,
    discover,
    extract,
    fill_editor,
    comments_status
)

from .database import History

ROOT = Path(__file__).resolve().parents[1]

MAX_CANDIDATES = 5


def run(login=False, url=None):

    from playwright.sync_api import sync_playwright
    from .notification import notify_article

    history = History(
        ROOT / "data" / "history.sqlite3"
    )

    with sync_playwright() as pw:

        context = pw.chromium.launch_persistent_context(
            str(ROOT / ".browser-session"),
            headless=False
        )

        try:

            page = (
                context.pages[0]
                if context.pages
                else context.new_page()
            )

            page.goto(
                HOME,
                wait_until="domcontentloaded"
            )

            if login:

                input(
                    "Faça login e pressione Enter "
                    "quando terminar: "
                )

                return

            if url:

                urls = [article_url(url)]

            else:

                page.locator(
                    'a[href*="/content/"]'
                ).first.wait_for(timeout=15000)

                urls = discover(page)

            candidates = [
                item for item in urls
                if item and not history.contains(
                    article_key(item)
                )
            ]

            if not candidates:

                print("Nenhum artigo novo encontrado.")

                return

            print(
                f"{len(candidates)} artigos encontrados."
            )

            for selected in candidates[:MAX_CANDIDATES]:

                print(f"\nAnalisando: {selected}")

                page.goto(
                    selected,
                    wait_until="domcontentloaded"
                )

                current_url = article_url(page.url)

                if not current_url:

                    print("Navegação inválida.")

                    return

                if article_key(current_url) != article_key(selected):

                    print("Redirecionamento inesperado.")

                    return

                title, body = extract(page)

                print(f"Artigo: {title}")

                status = comments_status(page)

                if status == "disabled":

                    print(
                        "Comentários indisponíveis neste artigo."
                    )

                    history.save(
                        article_key(selected),
                        title,
                        "skipped"
                    )

                    print("Procurando outro artigo...")

                    continue

                if status == "unknown":

                    print(
                        "Não foi possível identificar "
                        "o estado dos comentários."
                    )

                    input(
                        "Inspecione a página e pressione "
                        "Enter para encerrar."
                    )

                    return

                print("Editor de comentários disponível.")

                page.locator("h1").first.scroll_into_view_if_needed()

                preview = " ".join(
                    body.split()
                )[:180]

                approved = notify_article(
                    title,
                    preview,
                    selected
                )

                if not approved:

                    print("Artigo adiado.")

                    return

                print(
                    "Artigo aprovado. "
                    "Iniciando análise com Qwen..."
                )

                comment = draft_comment(
                    title,
                    body
                )

                print(f"\nRascunho:\n{comment}\n")

                if comments_status(page) != "available":

                    print(
                        "Editor indisponível. "
                        "Nenhuma interação realizada."
                    )

                    return

                try:

                    fill_editor(page, comment)

                except RuntimeError as exc:

                    print(
                        f"Editor não preenchido: {exc}"
                    )

                    input(
                        "Pressione Enter para encerrar."
                    )

                    return

                print(
                    "Rascunho inserido. "
                    "Revise e publique manualmente."
                )

                choice = input(
                    "Digite r para registrar como revisado, "
                    "s para ignorar, ou Enter para sair: "
                ).strip().lower()

                if choice in {"r", "s"}:

                    history.save(
                        article_key(selected),
                        title,
                        "reviewed"
                        if choice == "r"
                        else "skipped"
                    )

                return

            print(
                "Nenhum artigo adequado encontrado "
                "entre os candidatos analisados."
            )

        finally:

            context.close()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--login",
        action="store_true"
    )

    parser.add_argument("--url")

    args = parser.parse_args()

    run(args.login, args.url)
