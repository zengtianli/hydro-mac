# 五项 delivery 的装机回执事务修复（2026-10-17）

本轮 owner 为 Chapter 已登记身份 PID `57079` / `chapter-task:bfd3ab879e344976a72f354ac2084643`，所有写入前沿此身份核 claims，不新增或释放声明。具体责任范围为 `scripts/build-local.py` 的候选回执落点、`scripts/install-local.py` 的成功安装回执发布、新增 `Tests/test_local_install_receipt.py` 及本交接。保留 README、旧 handoff、perf、dist、素材、其他暂存和后台。本轮仅修 delivery-functionality、recovery、privacy、product_basics、native_ui 的共同回执问题，不做全产品审计。

共享资源沿原产品输出锁和 `sim_lane.BuildSlot(wait=0)`；本轮执行临时目录脚本回归和只读核验，不实际构建、签名、装机、启动 GUI、采样、推送、发版、部署或改授权。预算 30 分钟，完成条件为修复候选提前覆盖默认回执的路径，证明失败不改变已装回执、成功安装才发布真实原回执，保留生产来源及真实产物/签名校验，必要回归通过并本地提交。固定产品证据仍由原 jobs 脚本产出，不手写通过。

## 原因与修改

用户提供的五份原日志和相应固定 JSON 均已实读，实际错误一致：`ValueError: Product/receipt mismatch (build): expected 38, found 37`，尚未执行实际用例。product_basics 的 4/8 是四项用户数据/安装字节未变，不是四项基本功能已通过。

只读核验：已装 `/Applications/水利工具箱.app` 为 1.0.1 (37)，主程序 SHA256 `b3b81eb5f7fe41f70b1f8b790384f05330417420964f0a3a91db57694fd78bfe`；默认 `perf/build-receipt.json` 为 (38)，SHA256 `6e7dd242f28a86c42fb4447b893e84e26e88db59758014e534d09b5f47d10637`。真实装机 (37) 回执留在 `build/local-fast-_rqv4vxi/build-receipt.json`，SHA256 `12f789763c18906199867ce2dbe7ecadb1a027e6ac17a422f4c68ae111d068e6`，与原 installed-proof 一致；没有将它复制回默认回执。两份回执当前均有 `scripts/test_product.py` 改变，Chapter 的原生产环境返回 `SOP_BUILD_CURRENT=0`，不能靠选择旧回执覆盖该结果；Chapter 原 verifier 也拒绝直接引用旧 `build/local-fast-*` 命名空间。

上一轮已将测试候选改为独立回执，本轮还发现快装生产者同样在仅构建或安装失败前提前覆盖默认回执。修复后候选与实际原构建回执均放 `build/accept/local-fast-*/`；原 installer 只有实际替换、完整包内容、身份、签名、CLI 与安装后回读都成功后，才以原构建回执的原始字节原子更新默认回执，并将原回执及完整文件 manifest 保留在 `build/accept/installed-receipts/<receipt-sha256>/`。不重写源码摘要、构建时间或旧产物的来源。installer 来源验证复用 Chapter 原 `verify_build_receipt(..., code_only=True)`，检查完整生产输入集合；固定五项验收的 Chapter 环境和版本/SHA/图标/签名拒绝逻辑保持原样。

## 验证与接续

执行 `PYTHONDONTWRITEBYTECODE=1 /Users/tianli/Dev/.venv/bin/python -m pytest -n auto -p no:cacheprovider --basetemp=build/accept/delivery-receipt-transaction-20261017/pytest Tests/test_local_install_receipt.py Tests/test_product_test_receipt.py Tests/test_native_ui_acceptance.py Tests/test_delivery_acceptance.py -q`，实际退出 0，60 passed，13.56 秒。新增 14 项在临时目录使用真实 Chapter 回执生产/验证器和受控编译、签名/系统命令替身，验证仅构建、编译失败、75、安装失败、未证实候选、构建槽忙、完整替换后的原始回执发布与独立归档、生产源码新增/改变/删除、包或 manifest 变化、安装后 CLI 失败回滚；这是脚本回归，不能冒充实际产品构建、签名或五项正式验收通过。其余 46 项原回归继续通过。

三个 Python 文件 AST 检查及 `git diff --check` 通过；实际已装包的 `codesign --verify --deep --strict` 退出 0。回读已装构建号/主程序 SHA 与默认回执 SHA 均与开工一致，没有启动本人 App，没有修改任何 perf 原证据。没有环境类 75 或共享前提缺失，亦未重复执行已知相同差异的五项固定失败命令。

当前已装 (37) 与默认回执 (38) 的既有差异仍在，且本轮生产脚本已变化；本轮禁止装机，因此不通过修改证据或放宽校验消除差异。原 jobs 固定复验前需要 Chapter 既有装机阶段对齐真实产物与回执。CLI 接手先用 `chapter sop verify-build-receipt --app hydro-mac-oss --artifact '/Applications/水利工具箱.app' --json` 核差异；Chapter 在独立装机授权阶段的现有入口为 `PYTHONDONTWRITEBYTECODE=1 /Users/tianli/Dev/.venv/bin/python scripts/build-local.py --install`，完成后原 jobs 自动复验本轮五项，不运行会扩大范围的 `scripts/delivery/resume.py`。此缺口在本产品的实际装机状态，不是需要改 Chapter/其他组件实现的缺陷，不伪造外部 owner；装机决策由 Chapter 自身入口承接，本轮不新增本人决策。

本轮本地提交仅含上述两个实现脚本、一个测试文件和本交接；推送交 Chapter 处理，未推送不作为阻塞。Chapter 原声明保持不释放，其他会话的修改、暂存与后台全部保留。
