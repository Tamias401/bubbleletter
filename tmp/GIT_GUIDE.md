# Git 分支操作指南

## 当前分支状态

你现在在 `feature/数据库修复` 分支上，可以安全地进行修改，不会影响主分支。

## 常用操作

### 1. 查看所有分支
```bash
git branch          # 查看本地分支（* 表示当前分支）
git branch -a       # 查看所有分支（包括远程）
```

### 2. 切换分支
```bash
# 切换回主分支（main）
git checkout main

# 或者使用新语法
git switch main

# 切换回功能分支
git checkout feature/数据库修复
# 或
git switch feature/数据库修复
```

### 3. 查看提交历史
```bash
# 简洁版本
git log --oneline

# 图形化显示（包含分支）
git log --oneline --graph --all

# 查看最近5次提交
git log --oneline -5
```

### 4. 回退到之前的版本

#### 方法1：查看历史并回退（推荐）
```bash
# 1. 先查看提交历史，找到要回退的版本
git log --oneline

# 2. 回退到指定提交（保留工作区修改）
git checkout <提交ID>
# 例如：git checkout 355260e

# 3. 如果想创建新分支基于旧版本
git checkout -b fix/基于旧版本 <提交ID>
```

#### 方法2：使用相对引用
```bash
# 回退到上一个提交
git checkout HEAD~1

# 回退到上上个提交
git checkout HEAD~2
```

#### 方法3：重置（谨慎使用）
```bash
# 软重置（保留修改，只回退提交）
git reset --soft HEAD~1

# 混合重置（保留修改，回退提交和暂存区）
git reset --mixed HEAD~1

# 硬重置（完全回退，丢失修改）
git reset --hard HEAD~1  # ⚠️ 危险操作
```

### 5. 在新分支上工作

```bash
# 1. 确保在功能分支上
git branch  # 查看当前分支

# 2. 进行修改
# ... 编辑文件 ...

# 3. 查看修改
git status
git diff

# 4. 提交修改
git add .
git commit -m "修复数据库相关问题"

# 5. 如果需要合并回主分支
git checkout main
git merge feature/数据库修复
```

### 6. 比较分支差异

```bash
# 比较当前分支和主分支
git diff main..feature/数据库修复

# 查看两个分支的文件差异
git diff main..feature/数据库修复 --stat
```

## 回退到上一版的完整流程

### 场景1：只是想查看上一版，不修改
```bash
# 切换到主分支
git checkout main

# 查看文件（只读）
git show HEAD:psychological_platform/backend/app.py
```

### 场景2：想基于上一版创建新分支
```bash
# 1. 查看提交历史
git log --oneline

# 2. 基于主分支的最新提交创建新分支
git checkout main
git checkout -b feature/新功能

# 或者基于特定提交创建
git checkout -b feature/基于旧版本 355260e
```

### 场景3：想完全回退到上一版（丢弃当前修改）
```bash
# ⚠️ 警告：这会丢失未提交的修改

# 1. 先保存当前工作（可选）
git stash  # 暂存当前修改

# 2. 切换回主分支
git checkout main

# 3. 如果需要，恢复暂存的修改
git stash pop
```

## 安全提示

1. **在新分支上工作很安全**：不会影响主分支
2. **提交前先查看**：使用 `git status` 和 `git diff` 查看修改
3. **重要修改前备份**：使用 `git stash` 或创建新分支
4. **避免硬重置**：`git reset --hard` 会丢失未提交的修改

## 当前状态

- **主分支（main）**：包含初始提交的完整版本
- **功能分支（feature/数据库修复）**：可以安全地进行修改

你可以：
- ✅ 在功能分支上自由修改
- ✅ 随时切换回主分支查看原版本
- ✅ 修改完成后合并回主分支
- ✅ 如果修改有问题，直接删除功能分支，主分支不受影响

## 快速参考

```bash
# 查看当前分支
git branch

# 切换分支
git checkout main                    # 切换到主分支
git checkout feature/数据库修复      # 切换回功能分支

# 查看提交历史
git log --oneline

# 查看文件修改
git status
git diff

# 提交修改
git add .
git commit -m "提交信息"

# 合并分支（在主分支上执行）
git checkout main
git merge feature/数据库修复
```



