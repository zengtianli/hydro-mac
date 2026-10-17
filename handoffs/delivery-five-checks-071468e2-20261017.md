# 五项 delivery 失败复核与原队列接续（2026-10-17）

本轮 owner 为 Chapter PID `24681` / `chapter-task:071468e232744485866a68752a434f2f`，沿派出者身份核对原 claims，不另开或释放声明。范围仅 delivery-functionality、delivery-recovery、delivery-privacy、delivery-product_basics、delivery-native_ui；预算 15 分钟。具体写入仅本交接及忽略目录 `build/accept/delivery-five-checks-071468e2/` 的脚本输出；实现和验收脚本没有新增修改。保留其他会话的 README、旧交接、perf、dist、素材、暂存和后台。

完成条件为核实五项原始失败、确认现有修复是否覆盖根因、完成必要回归与只读产物核验、本地提交交接。共享资源仅 pytest 并行临时目录，不实际编译、签名、启动 GUI/模拟器、测性能、装机、推送、发布、部署或修改授权；不新增锁和队列。

## 原件与原因

实读用户提供的五个 workbench 日志及相应 JSON/detail：

- `perf/acceptance/run-s6exqwar/functionality.json`
- `perf/acceptance/run-cgemby64/recovery.json`
- `perf/acceptance/run-3i5hc1f5/privacy.json`
- `perf/acceptance/run-cx_brosy/product_basics.json`
- `perf/acceptance/run-xj_rldnt/native_ui.json`

五项均为 `ValueError: Product/receipt mismatch (build): expected 38, found 37`，实际产品用例尚未开始；product_basics 的 4/8 只是四项用户数据和装机字节未变，不能当作功能通过。

开工 HEAD 为 `0831c1f433616b2aa8461d387ed04aea182e0973`，现有 `101ddd1` 已将测试候选回执隔离；`0831c1f` 已将快装候选回执隔离，且只在真实安装替换、完整包内容、签名、CLI 和安装后核验成功后发布原始构建回执。已复读这两项实现及回归，不再重复修同一实现，不恢复旧回执、不重写旧包来源、不放宽校验。现有验收沿用 Chapter 的 `SOP_CODE_BINDING_SHA256` / `SOP_BUILD_CURRENT`，仍核实际产物版本、二进制、图标和签名。

现场已装为 1.0.1 (37)，主程序 SHA256 `b3b81eb5f7fe41f70b1f8b790384f05330417420964f0a3a91db57694fd78bfe`；默认回执仍为 (38)，回执 SHA256 `6e7dd242f28a86c42fb4447b893e84e26e88db59758014e534d09b5f47d10637`。原生产绑定环境实际返回 `SOP_BUILD_CURRENT=0`，摘要 `60b7f26d3c7253f63ee54e55c4a695f30feecd069a10a204fae40b4a8e77483c`，与四项原失败输入相同。当前不是新实现缺陷，而是修复后的生产者尚未通过实际装机事务消除已有差异。

## 本轮验证

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/tianli/Dev/.venv/bin/python -m pytest -n auto -p no:cacheprovider --basetemp=build/accept/delivery-five-checks-071468e2/pytest Tests/test_local_install_receipt.py Tests/test_product_test_receipt.py Tests/test_native_ui_acceptance.py Tests/test_delivery_acceptance.py -q
```

退出 0，60 passed，18.14 秒；完整输出 `build/accept/delivery-five-checks-071468e2/pytest.log`。覆盖候选不覆盖装机回执、安装成功才发布原始回执、失败回滚、来源文件新增/删除/改变、真实产物差异拒绝、Chapter 环境合同、工作树证据落点与资源 75 原样保留；这是脚本回归，不冒充五项真实产品验收通过。

原只读入口 `chapter sop verify-build-receipt --app hydro-mac-oss --artifact '/Applications/水利工具箱.app' --json` 退出 1，原输出保存在 `build/accept/delivery-five-checks-071468e2/installed-receipt.json`，明确 `read_only: true`、`ok: false`、原因“装机可执行文件/版本/图标与构建 receipt 不符”。实际 `codesign --verify --deep --strict` 退出 0；`git diff --check` 通过。结束回读的已装构建/主程序及默认回执 SHA 与开工相同。未重复运行同因未变的五项固定失败脚本，没有改动 perf 原证据或手写通过。

## 原队列与剩余条件

只读 `chapter jobs --app hydro-mac-oss --active --json` 原输出为 `build/accept/delivery-five-checks-071468e2/jobs.json`：原安装作业 `5ac7b869f5994e6e940083a0a6b02736` 为 queued / `pool_capacity`，admitted、ready 均为 true；其他既有 perf/test 作业保留。本轮不新建、催跑、取消或更改这些作业，不在本修复会话执行装机。

五项正式验收仍待原安装作业取得构建槽，经修复后的现有入口完成实际装机及回执对齐，再由 Chapter 原 jobs 固定复验。该等待是本产品的装机前提，不是已证实需要改 Chapter/其他组件实现的缺陷，不伪造外部 owner，不新增本人决策。用户在本仓 CLI 接手的只读下一步：

```sh
chapter jobs --app hydro-mac-oss --active --json
chapter sop verify-build-receipt --app hydro-mac-oss --artifact '/Applications/水利工具箱.app' --json
```

仅本交接本地提交；推送交 Chapter，未推送不是阻塞。本轮仓内核验和交接完成，五项正式验收未通过，等待原队列自动接续；不把本地测试通过记成已装通过。

## 四项固定失败复核：78f705d8（2026-10-17）

本轮 owner 为派出者 PID `78869` / `chapter-task:78f705d8c2bd45398c355254f1f5bcce`，写前已沿该精确身份检查本文件 claims，不另声明或释放。范围仅 delivery-functionality、delivery-recovery、delivery-privacy、delivery-product_basics；预算 15 分钟。原件与现有修复核对后，具体写入收敛为本节，无新增实现或验收脚本修改；保留其他会话 README、旧交接、perf、dist、素材、暂存和后台。共享资源仅只读文件、Chapter 查询、签名核验和本地 Git 提交，不使用构建槽、模拟器、GUI 或性能窗口。完成条件为核实四项原因、确认现有修复及原队列状态、更新交接并本地提交；不把排查完成写成正式验收通过。

已实读本轮四份原 workbench 日志，以及下列固定 JSON、detail 和 detail 指向的 raw；四份 raw 的实际 SHA256 均与 detail 一致：

| 检查 | workbench 日志文件 | 固定证据目录（相对本仓 perf/acceptance） |
| --- | --- | --- |
| functionality | `293c431403484398bfee3dbdbcab6434.log` | `run-ss22oa7l/` |
| recovery | `6df5db92c870477381c1064a77ca36fc.log` | `run-8d5h15fk/` |
| privacy | `eec9694062694f31989036f5cedf4318.log` | `run-_k27y0ke/` |
| product_basics | `a902a2341f1e4f9f820567b33be59e24.log` | `run-7w45cab2/` |

四项仍在实际产品用例开始前报 `ValueError: Product/receipt mismatch (build): expected 38, found 37`。product_basics 的 4/8 仍只是四项用户数据和装机字节未变检查，四项 execution_completed 均为 false。当前已装仍为 1.0.1 (37)，主程序 SHA256 `b3b81eb5f7fe41f70b1f8b790384f05330417420964f0a3a91db57694fd78bfe`；默认回执 SHA256 仍为 `6e7dd242f28a86c42fb4447b893e84e26e88db59758014e534d09b5f47d10637`，要求构建 (38)，主程序 SHA256 `efe5b6c4d47dd4db25583c265b96b22e3943408f012178d2fbb0bdc4c0d4e4c9`。

Chapter 原只读 `verify-build-receipt` 对已装包退出 1，返回 `read_only: true`、`ok: false`，原因仍为“装机可执行文件/版本/图标与构建 receipt 不符”；`codesign --verify --deep --strict` 对已装包退出 0。原生产环境实际返回 `SOP_BUILD_CURRENT=0`、`SOP_CODE_BINDING_SHA256=60b7f26d3c7253f63ee54e55c4a695f30feecd069a10a204fae40b4a8e77483c`。实际版本/二进制差异不能归为环境类 75，也不能通过切换到候选或复制旧回执来消除。

已复读 `build-local.py`、`install-local.py`、`test_product.py`、共用 `product_checks.py` 和 `product_basics.py`：`101ddd1` / `0831c1f` 的候选回执隔离与成功安装后发布原始回执修复仍在，验收已消费 Chapter 生产绑定并核实际产物/签名；本轮未发现可据实新增修复的代码缺陷。`git diff --name-only 0831c1f..HEAD -- scripts Tests Sources cli build.sh project.yaml` 为空，工作区这些文件也未修改，故复用上节原 `pytest.log` 中 60 passed / 18.14 秒的脚本回归证据，不重复测试。`git diff --check` 通过；未执行四项同因未变的固定失败脚本，未手写或修改 perf 通过证据。

本次只读队列仍有原装机作业 `5ac7b869f5994e6e940083a0a6b02736`，状态 queued、waiting_on 为 pool_capacity、message 为“构建槽占用”，admitted / ready 均为 true；既有 test / perf 作业保留。正式四项验收等待该原作业取得槽并完成真实装机与回执对齐，再由原 jobs 自动复验。本轮禁止装机，不新建、催跑、取消或改原作业及授权；该等待由原队列自动处理，没有已证实须修改 Chapter 或其他产品实现的缺陷，无需本人决策。

CLI 接手时，cd 进本仓后执行 `chapter jobs --app hydro-mac-oss --active --json` 查看原装机作业，或用 `chapter sop verify-build-receipt --app hydro-mac-oss --artifact '/Applications/水利工具箱.app' --json` 只读核对实际差异；不运行会扩大本轮范围的 `scripts/delivery/resume.py`。本轮仅本节本地提交，推送由 Chapter 处理，未推送不是阻塞；原 claims 不释放。
