from playwright.sync_api import sync_playwright
import os
import time

def scan_to_login(account_name):
    os.makedirs("./auth", exist_ok=True)

    with sync_playwright() as p:
        # 启动浏览器（非无头模式，方便扫码）
        browser = p.chromium.launch(headless=False, channel="chrome")
        context = browser.new_context()
        page = context.new_page()

        # 跳转到快手创作者平台
        page.goto("https://passport.kuaishou.com/pc/account/login/?sid=kuaishou.web.cp.api&callback=https%3A%2F%2Fcp.kuaishou.com%2Frest%2Finfra%2Fsts%3FfollowUrl%3Dhttps%253A%252F%252Fcp.kuaishou.com%252Fprofile%26setRootDomain%3Dtrue")

        # 检查是否已经登录（如果之前登录过，这里可能会直接跳转）
        if "passport" not in page.url:
            print("检测到可能已登录，正在验证...")
        else:
            print("请使用快手App扫描二维码登录...")
            # 等待用户扫码并登录成功
            # 方法1：等待URL变化（登录成功后通常跳转到首页）
            page.wait_for_url("https://cp.kuaishou.com/**", timeout=120000)  # 最长等待2分钟
            print("检测到URL变化，登录可能成功")

            # 方法2：等待一个登录后才能看到的元素（更可靠）
            # page.wait_for_selector("text=作品数据", timeout=120000)

        # 登录成功，保存存储状态（cookies + localStorage）
        storage_path = f"./auth/{account_name}.json"
        context.storage_state(path=storage_path)
        print(f"登录状态已保存到 {storage_path}")

        # 关闭浏览器
        browser.close()
        return storage_path

if __name__ == "__main__":
    # 为账号 "kuaishou_1" 执行扫码登录并保存状态
    scan_to_login("kuaishou_1")