import asyncio
import csv
import json
import random
from asyncio import sleep

from playwright.async_api import async_playwright

from common.utils import load_config
from common.navigator import Navigator, get_logger


async def main():
    cfg = load_config()
    url = 'https://haraj.com/en/tags/%D8%AD%D8%B1%D8%A7%D8%AC%20%D8%A7%D9%84%D8%B9%D9%82%D8%A7%D8%B1'
    parsed_pages = 0
    logger = get_logger(cfg)
    data = {}
    load_more = '//button[@data-testid="posts-load-more"]'
    async with async_playwright() as p:
        with open('output.csv', encoding='utf-8', mode='w') as f:
            writer = csv.DictWriter(f, ['title', 'found_tags', 'link'])
            navigator = Navigator(p, cfg)
            await navigator.goto(url)
            load_more_btn = await navigator.wait_for(load_more, state="attached")
            if load_more_btn:
                logger.trace("load more button found")
                await load_more_btn.scroll_into_view_if_needed()
                await load_more_btn.click()
            while url:
                headers = await navigator.page().query_selector_all('//div[@data-testid="post-item"]')
                logger.trace(f"found items: {len(headers)}")
                new_items = 0
                for header in headers:
                    link_in = await header.query_selector("//a")
                    link_url = await link_in.get_attribute('href')
                    if link_url in data:
                        continue
                    new_items += 1
                    title = await header.query_selector("//h3")
                    title = await title.text_content()
                    tags = await header.query_selector_all("//div/a")
                    logger.trace(f"found: {link_url}: {title}")
                    await header.scroll_into_view_if_needed()
                    found_tags = []
                    for tag in tags:
                        t = await tag.inner_text()
                        if t == title:
                            continue
                        found_tags.append(t)
                    data[link_url] = {'title': title, "found_tags": found_tags,
                                      'link': cfg.core.base_url + '/' + link_url}
                    wait_for = random.random() * 5
                    if new_items != 0:
                        await sleep(wait_for)
                if new_items == 0:
                    logger.info(f"done! found: {len(data)} items")
                    break
                for (k, d) in data.items():
                    writer.writerow(d)
                f.flush()


if __name__ == '__main__':
    asyncio.run(main())
