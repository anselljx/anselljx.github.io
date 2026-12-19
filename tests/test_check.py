import io
import subprocess

from PIL import Image

import check


def test_valid_dist_passes(dist_factory, tmp_path):
    root = dist_factory(tmp_path)
    issues, warnings, pages = check.check_dist(root)
    assert issues == []
    assert pages == 3


def test_dead_link_is_reported(dist_factory, tmp_path):
    root = dist_factory(tmp_path)
    path = root / "dist" / "index.html"
    path.write_text(path.read_text(encoding="utf-8").replace("</body>", '<a href="/missing.html">x</a></body>'), encoding="utf-8")
    issues, _, _ = check.check_dist(root)
    assert any("链接目标不存在：/missing.html" in issue for issue in issues)


def test_missing_image_is_reported(dist_factory, tmp_path):
    root = dist_factory(tmp_path)
    path = root / "dist" / "index.html"
    path.write_text(path.read_text(encoding="utf-8").replace("</body>", '<img src="/images/missing.png"></body>'), encoding="utf-8")
    issues, _, _ = check.check_dist(root)
    assert any("链接目标不存在：/images/missing.png" in issue for issue in issues)


def test_third_party_resource_is_reported(dist_factory, tmp_path):
    root = dist_factory(tmp_path)
    path = root / "dist" / "index.html"
    path.write_text(path.read_text(encoding="utf-8").replace("</body>", '<img src="https://example.com/x.png"></body>'), encoding="utf-8")
    issues, _, _ = check.check_dist(root)
    assert any("第三方资源" in issue for issue in issues)


def test_missing_favicon_is_reported(dist_factory, tmp_path):
    root = dist_factory(tmp_path)
    (root / "dist" / "favicon.ico").unlink()
    issues, _, _ = check.check_dist(root)
    assert any("favicon.ico → 文件不存在" in issue for issue in issues)


def test_draft_warning_is_printed(dist_factory, tmp_path):
    root = dist_factory(tmp_path)
    draft = root / "src" / "blog" / "draft.md"
    draft.parent.mkdir(parents=True)
    draft.write_text("---\ndraft: true\n---\n\nBody.\n", encoding="utf-8")
    issues, warnings, _ = check.check_dist(root)
    assert issues == []
    assert any("这些文件在公开仓库里仍然可见" in warning for warning in warnings)


def test_scan_text_detects_secrets_paths_and_emails():
    token = "gh" + "p_" + "abcdefgh"
    local_path = "C:" + "\\Users\\" + "someone"
    email = "user" + "@" + "example.com"
    issues = check.scan_text(" ".join([token, local_path, email]), "file.txt", set())
    assert any("GitHub token" in issue for issue in issues)
    assert any("本机路径" in issue for issue in issues)
    assert any("非白名单邮箱" in issue for issue in issues)


def test_scan_text_allows_configured_email():
    email = "user" + "@" + "example.com"
    assert check.scan_text("contact " + email, "file.txt", {email}) == []


def test_image_issues_detects_exif():
    image = Image.new("RGB", (8, 8), (255, 255, 255))
    exif = Image.Exif()
    exif[0x010E] = "metadata"
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", exif=exif)
    assert check.image_issues(buffer.getvalue(), "x.jpg")


def test_check_privacy_scans_tracked_files(tmp_path):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    (tmp_path / "secret.txt").write_text("x " + "gh" + "p_" + "abcdefgh", encoding="utf-8")
    subprocess.run(["git", "add", "secret.txt"], cwd=tmp_path, check=True, capture_output=True)
    issues = check.check_privacy(tmp_path)
    assert any("GitHub token" in issue for issue in issues)


def test_check_privacy_staged_files(tmp_path):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    (tmp_path / "secret.txt").write_text("x " + "gh" + "p_" + "abcdefgh", encoding="utf-8")
    subprocess.run(["git", "add", "secret.txt"], cwd=tmp_path, check=True, capture_output=True)
    issues = check.check_privacy(tmp_path, staged=True)
    assert any("GitHub token" in issue for issue in issues)
