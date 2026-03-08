import os
import time
from playwright.sync_api import sync_playwright

def publish_to_kuaishou(video_path, title, tags=None, auth_file="./auth/kuaishou_1.json"):
    """
    使用已保存的登录态自动发布视频到快手
    :param video_path: 本地视频文件的绝对路径
    :param title: 视频标题
    :param tags: 话题标签列表，例如 ["Python", "自动化"]
    :param auth_file: 保存的登录态 JSON 文件路径
    """
    # 检查必要文件是否存在
    if not os.path.exists(auth_file):
        raise FileNotFoundError(f"登录态文件不存在: {auth_file}")
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    with sync_playwright() as p:
        # 启动浏览器（建议使用本地 Chrome，兼容性更好）
        browser = p.chromium.launch(
            headless=False,          # 设为 False 可以观察操作过程
            channel="chrome",         # 使用本地安装的 Chrome
            args=['--disable-blink-features=AutomationControlled']  # 隐藏自动化特征
        )

        # 创建上下文时直接加载之前保存的登录态
        context = browser.new_context(storage_state=auth_file)
        page = context.new_page()

        # 设置默认超时（如查找元素最多等待30秒）
        page.set_default_timeout(30000)

        # 1. 直接进入快手创作者发布页
        publish_url = "https://cp.kuaishou.com/article/publish/video"
        page.goto(publish_url)

        # 2. 检查是否真的已登录（通过页面元素判断）
        #    如果页面出现登录框或跳转到登录页，说明登录态失效，需要重新扫码
        if "passport" in page.url or page.locator("text=密码登录").is_visible():
            raise Exception("登录态已过期，请重新运行扫码登录脚本")

        print("登录成功，开始上传视频...")

        # 3. 上传视频文件
        #    文件选择器通常是隐藏的 input[type=file]，Playwright 可以直接操作
        file_input = page.locator("input[type=file]").first
        file_input.set_input_files(video_path)

        # 4. 等待上传完成（一般会出现进度条，直到出现“上传成功”或按钮变为可点击）
        #    可以等待上传列表中出现某个特定元素，例如 Ant Design 的上传完成标记
        page.wait_for_selector(".ant-upload-list-item-done", timeout=120000)  # 最长等待2分钟
        print("视频上传完成")

        # 5. 填写标题
        title_input = page.locator("input[placeholder*='标题']").first
        title_input.fill(title)

        # 6. 填写话题标签（如果需要）
        if tags:
            # 点击“添加话题”按钮（根据实际文本定位）
            add_tag_btn = page.locator("button:has-text('添加话题')").first
            if add_tag_btn.is_visible():
                add_tag_btn.click()
                time.sleep(1)  # 等待标签输入框出现
                for tag in tags:
                    tag_input = page.locator("input[placeholder*='搜索或输入']").first
                    tag_input.fill(tag)
                    page.keyboard.press("Enter")  # 按回车确认
                    time.sleep(0.5)
            else:
                print("未找到添加话题按钮，跳过标签")

        # 7. 点击发布按钮
        publish_btn = page.locator("div._button_3a3lq_1._button-primary_3a3lq_60").first
        publish_btn.click()
        print("发布按钮已点击，等待发布结果...")

        # 8. 等待发布成功提示（如“发布成功”文本出现）
        try:
            page.wait_for_selector("text=发布成功", timeout=60000)
            print("视频发布成功！")
        except Exception as e:
            print("发布后未检测到成功提示，请手动检查页面状态")
            # 可以在这里截图保存现场，便于调试
            page.screenshot(path="publish_result.png")

        # 关闭浏览器
        context.close()
        browser.close()

if __name__ == "__main__":
    # 使用示例
    publish_to_kuaishou(
        video_path=r"d:\back_v.mp4",          # 替换为你的视频路径
        title="Python自动发布的视频 #测试",             # 标题
        tags=["Python", "自动化", "Playwright"],       # 可选标签
        auth_file="./auth/kuaishou_1.json"             # 登录态文件
    )