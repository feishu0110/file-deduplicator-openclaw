# GitHub同步脚本

# 设置工作目录
$workDir = "c:\Users\FlyBok\WorkBuddy\20260313102940"
Set-Location $workDir

# 1. 初始化git仓库（如果还没有）
if (-not (Test-Path ".git")) {
    Write-Host "初始化Git仓库..." -ForegroundColor Green
    git init
}

# 2. 配置git用户信息
Write-Host "配置Git用户信息..." -ForegroundColor Green
git config user.name "FlyBok"
git config user.email "feishu0110@users.noreply.github.com"

# 3. 添加文件
Write-Host "添加文件到Git..." -ForegroundColor Green
git add .
gitignore

# 4. 提交代码
Write-Host "提交代码..." -ForegroundColor Green
git commit -m "feat: 文件去重工具

- 使用SHA256哈希检测重复文件
- 树形可视化界面
- 自动化测试100%通过
- 公众号文章和图片"

# 5. 查看状态
Write-Host "`nGit状态:" -ForegroundColor Yellow
git status

Write-Host "`n提交历史:" -ForegroundColor Yellow
git log --oneline

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "代码已提交到本地仓库！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

# 6. 提示如何推送到GitHub
Write-Host "`n下一步操作:" -ForegroundColor Yellow
Write-Host "1. 在GitHub创建新仓库: https://github.com/new"
Write-Host "2. 仓库名建议: file-deduplicator-openclaw"
Write-Host "3. 运行以下命令推送"
Write-Host "   git remote add origin https://github.com/feishu0110/file-deduplicator-openclaw.git" -ForegroundColor White
Write-Host "   git branch -M main" -ForegroundColor White
Write-Host "   git push -u origin main" -ForegroundColor White
