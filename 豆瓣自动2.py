import asyncio
from pyppeteer import launch

# 定义窗口大小
width, height = 1366, 768


async def get_movies(page, url):
    await page.goto(url)
    await page.waitForXPath('//div[@class="item"]')

    title_elements = await page.xpath('//div[@class="info"]//div[@class="hd"]/a/span[1]')
    titles = list()
    for element in title_elements:
        # 修正：使用 => 而不是 =?
        title = await page.evaluate('(element) => element.textContent', element)
        titles.append(title.strip())

    # 获取下一页链接
    next_page = await page.xpath('//span[@class="next"]/a')
    if next_page:
        next_page_url = await page.evaluate('(element) => element.href', next_page[0])
        # 递归获取下一页的电影标题
        next_titles = await get_movies(page, next_page_url)
        titles.extend(next_titles)  # 使用 extend 而不是 append

    return titles


async def main():
    browser = await launch(
        headless=False,
        executablePath='C:/Program Files/Google/Chrome/Application/chrome.exe',
        args=[
            '--disable-infobars',
            f'--window-size={width},{height}',
            '--disable-blink-features=AutomationControlled'
        ]
    )
    page = await browser.newPage()

    try:
        url = 'https://movie.douban.com/top250'
        titles_list = await get_movies(page, url)
        print(f"共获取到 {len(titles_list)} 部电影")
        for i, title in enumerate(titles_list, 1):
            print(f"{i}. {title}")
    except Exception as e:
        print(f"错误: {e}")
    finally:
        await browser.close()


if __name__ == '__main__':
    # 使用 asyncio.run() 替代已弃用的方法
    asyncio.run(main())