import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.goto("file:///home/claude/demo-pdf/guide2.html")
        await pg.wait_for_timeout(800)
        await pg.pdf(path="/home/claude/demo-pdf/DistributorOS-Product-Walkthrough.pdf", width="297mm", height="210mm", print_background=True, prefer_css_page_size=True)
        await b.close()
asyncio.run(main())
