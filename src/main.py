import argparse
from pathlib import Path
from .agent import draft_comment
from .browser import HOME, article_url, article_key, discover, extract, fill_editor
from .database import History

ROOT = Path(__file__).resolve().parents[1]


def run(login=False, url=None):
    from playwright.sync_api import sync_playwright
    from .notification import notify_article
    history = History(ROOT / 'data' / 'history.sqlite3')
    with sync_playwright() as pw:
        context = pw.chromium.launch_persistent_context(str(ROOT / '.browser-session'), headless=False)
        try:
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(HOME, wait_until='domcontentloaded')
            if login:
                input('Faça login na janela e pressione Enter aqui quando terminar: ')
                return
            if url:
                urls = [article_url(url)]
            else:
                page.locator('a[href*="/content/"]').first.wait_for(timeout=15000)
                urls = discover(page)
            selected = next((u for u in urls if u and not history.contains(article_key(u))), None)
            if not selected:
                print('Nenhum artigo novo encontrado no histórico local.')
                return
            page.goto(selected, wait_until='domcontentloaded')
            if not article_url(page.url):
                raise RuntimeError('A navegação não terminou em um artigo AWS válido.')
            title, body = extract(page)
            print(f'Artigo: {title}\n{selected}')
            preview = ' '.join(body.split())[:180]
            if not notify_article(title, preview, selected):
                print('Artigo adiado. Nenhuma interação realizada.')
                return
            comment = draft_comment(title, body)
            print(f'\nRascunho:\n{comment}\n')
            try:
                fill_editor(page, comment)
            except RuntimeError as exc:
                print(f'Editor não preenchido: {exc}')
                input('Pressione Enter para encerrar e ajustar o seletor: ')
                return
            print('Rascunho inserido. Leia o artigo, revise e publique manualmente se desejar.')
            choice = input('Digite r para registrar como revisado, s para ignorar, ou Enter para não registrar: ').strip().lower()
            if choice in {'r','s'}:
                history.save(article_key(selected), title, 'reviewed' if choice == 'r' else 'skipped')
        finally:
            context.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--login', action='store_true')
    parser.add_argument('--url')
    args = parser.parse_args()
    run(args.login, args.url)
