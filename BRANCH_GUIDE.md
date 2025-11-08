# 分支开发指南

## 当前分支结构

```
main (主分支)
  └── 355260e 初始提交：心理交互平台完整版本

feature/数据库修复 (稳定版本)
  ├── 355260e 初始提交
  ├── 458a64b 功能版本：实现基本的信息回复功能
  ├── d5c9196 docs: 添加版本信息文档
  └── [最新] 数据库初始化修复
  └── tag: v1.0-working (稳定版本标记)

feature/新功能开发 (当前分支) ← 你在这里
  └── 基于 feature/数据库修复 的最新提交
```

## 分支说明

### main
- **用途**：主分支，包含初始版本
- **状态**：稳定，用于发布

### feature/数据库修复
- **用途**：修复和功能开发分支
- **状态**：✅ 稳定运行版本
- **标签**：v1.0-working（可随时回退）

### feature/新功能开发
- **用途**：当前开发分支，用于添加新功能
- **状态**：🔄 开发中
- **基于**：feature/数据库修复 的最新提交

## 常用操作

### 1. 查看当前分支
```bash
git branch
# * 表示当前分支
```

### 2. 切换分支
```bash
# 切换到主分支
git checkout main

# 切换到功能分支
git checkout feature/数据库修复

# 切换回开发分支
git checkout feature/新功能开发
```

### 3. 在新分支上开发

```bash
# 确保在开发分支上
git checkout feature/新功能开发

# 进行开发...
# 编辑文件...

# 查看修改
git status
git diff

# 提交修改
git add .
git commit -m "feat: 添加新功能描述"

# 继续开发...
```

### 4. 查看分支差异

```bash
# 查看当前分支和主分支的差异
git diff main..feature/新功能开发

# 查看文件差异统计
git diff main..feature/新功能开发 --stat
```

### 5. 合并分支（功能完成后）

```bash
# 方式1：合并到主分支
git checkout main
git merge feature/新功能开发

# 方式2：合并到数据库修复分支
git checkout feature/数据库修复
git merge feature/新功能开发
```

### 6. 创建新分支

```bash
# 基于当前分支创建新分支
git checkout -b feature/另一个新功能

# 基于特定提交创建分支
git checkout -b feature/基于旧版本 <提交ID>

# 基于标签创建分支
git checkout -b restore-v1.0 v1.0-working
```

## 开发流程建议

### 1. 开始新功能开发
```bash
# 确保在最新版本上
git checkout feature/数据库修复
git pull  # 如果有远程仓库

# 创建新功能分支
git checkout -b feature/新功能名称

# 开始开发...
```

### 2. 开发过程中
```bash
# 定期提交代码
git add .
git commit -m "feat: 功能描述"

# 查看提交历史
git log --oneline -5
```

### 3. 功能完成后
```bash
# 确保所有代码已提交
git status

# 合并到主分支或功能分支
git checkout feature/数据库修复
git merge feature/新功能名称

# 如果需要，创建新标签
git tag -a v1.1-new-feature -m "新功能版本"
```

### 4. 如果功能有问题
```bash
# 回退到稳定版本
git checkout v1.0-working

# 或基于稳定版本创建新分支
git checkout -b feature/重新开发 v1.0-working
```

## 分支命名规范

建议使用以下命名规范：

- `feature/功能名称` - 新功能开发
- `fix/问题描述` - 问题修复
- `refactor/重构内容` - 代码重构
- `docs/文档更新` - 文档更新

示例：
- `feature/用户头像上传`
- `fix/登录验证问题`
- `refactor/代码结构优化`
- `docs/API文档更新`

## 当前状态

✅ **当前分支**：`feature/新功能开发`  
✅ **基于版本**：feature/数据库修复 的最新提交  
✅ **稳定版本**：v1.0-working（可随时回退）  
✅ **可以开始**：添加新功能

## 快速参考

```bash
# 查看所有分支
git branch -a

# 查看当前分支
git branch

# 切换分支
git checkout <分支名>

# 创建并切换分支
git checkout -b <新分支名>

# 查看提交历史
git log --oneline --graph --all

# 查看标签
git tag -l

# 回退到稳定版本
git checkout -b restore v1.0-working
```

现在可以在 `feature/新功能开发` 分支上自由开发新功能了！

