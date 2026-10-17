# 本轮 native_ui 失败修复（2026-10-17）

本轮仅修 delivery-native_ui；owner 为 Chapter 已登记身份 `chapter-task:41fafbbf3ad64543b60ed2179d2e04b8` / PID 63127，写前沿该身份核 claims，不另登记或释放。只修改 `scripts/accept/product_checks.py` 的共用产物/源码校验和错误报告、`scripts/test_product.py` 的回执输入列表、新增 `Tests/test_native_ui_acceptance.py`，以及本交接；保留其他会话的 README、既有 handoff、perf、dist、素材、暂存和后台。

原失败日志为 `/Users/tianli/Library/Application Support/app-sop/workbench/logs/fc5e3f2ff3244e16a473fe46a26a8c57.log`；原验收 `perf/acceptance/run-ecj79rtr/native_ui.json` 只有 `execution_completed=false`，raw 的 binding/cases 为空、error 为空，尚未执行界面自检。现查已装包为 1.0.1 (31)，默认 `perf/build-receipt.json` 及现有 `build/release/水利工具箱.app` 为 (32)；原无消息 assert 丢失了实际不匹配原因。

完成条件：生产源码绑定消费 Chapter 的 `SOP_CODE_BINDING_SHA256` / `SOP_BUILD_CURRENT`，无这两个变量时复用原只读 receipt verifier；保留实际 bundle、版本、可执行文件和签名核验；回归证明验收脚本变化不误伤、生产输入变化及真实产物不匹配仍拒绝；候选包离屏 native_ui 检查通过后本地提交。原候选来源集合不完整，故使用共享 `sim_lane.BuildSlot(wait=0)` 在独立目录真实构建一次，不覆盖现有 build/release 或 perf 回执；离屏验收不占模拟器/性能安静门、不启动本人 App。证据由原脚本写入 `build/accept/native-ui-repair-20261017/`。不装机、推送、发版、部署或改授权，固定复验交原 jobs 队列。

Chapter 的原 verifier 还查出默认回执未覆盖 `sop.source` 的 `icon/AppIcon.png` 及 `icon/AppIcon.iconset/*.png`，生产内容未变但来源集合不完整。已修正原构建生产者的 patterns 为 `icon/**`，并移除不属于生产输入的 `scripts/accept/*.py`。旧回执不修改、不补写通过；下一次真实构建沿原生产者覆盖完整输入。

最终验证与边界：

- `PYTHONDONTWRITEBYTECODE=1 /Users/tianli/Dev/.venv/bin/python -m pytest -n auto -p no:cacheprovider --basetemp=build/accept/native-ui-repair-20261017/pytest Tests/test_native_ui_acceptance.py -q`：19 passed，4.70 秒。覆盖 Chapter 环境优先、缺失/坏环境拒绝、直接调用原 verifier、验收/测试脚本变化、生产文件新增/删除/改变、包内 CLI 变化、截断回执、PNG 图标输入覆盖、真实版本/二进制/图标/签名不匹配以及固定入口的明确错误证据。
- 实际隔离构建位于 `build/accept/native-ui-repair-20261017/workspace/`，使用原 build.sh（Swift/Rust 自包含包），并由 Chapter 原 `app_sop.build_receipt` 在真实构建前后绑定生产输入，生成同目录上级 `build-receipt.json`；`verify_build_receipt(..., code_only=True)` 返回 true。没有给旧包补写来源，没有调用 prepare_release、签名发行/公证或装机入口；只含原 build.sh 的本地 ad-hoc 构建签名。
- 固定脚本 `scripts/accept/native_ui.py --app "$PWD/build/accept/native-ui-repair-20261017/workspace/build/水利工具箱.app" --receipt "$PWD/build/accept/native-ui-repair-20261017/build-receipt.json"`，配 `SOP_OUT_DIR="$PWD/build/accept/native-ui-repair-20261017/candidate-check"`：退出 0、44/44 actual checks；真实 raw 为 `build/accept/native-ui-repair-20261017/candidate-check/native_ui-04309c39854b4c7da47dd3940d30ebe1/raw.json`，SHA256 `3489788d354e02ca7117af396cc3d1d841b336929392b3a0143287af7f45a5b5`。涵盖八计算器后端、离屏渲染、实际 mounted 降雨按钮与六步管线、搜索导航、关闭、无可见窗口/激活；已核读 `ui/native-ui-rainfall-actions.png` 的侧栏和结果文字。
- 已装路径另用相同固定脚本、独立 `installed-check/` 输出回读，退出 1，明确 `ValueError: Product/receipt mismatch (build): expected 32, found 31`。这是实际产物差异，不能返回 75 或伪报通过。已装可执行文件最终仍为构建 31 / SHA256 `4e05a5408cd4eb66cce14d60080a6a0cf4ddfcd7ea850df0441605a54f56fd6e`，与开工读数相同。候选通过不代表当前已装包通过。
- 三个 Python 文件语法检查及 `git diff --check` 通过；本地提交只包含本轮两个脚本、新增测试与本交接，不提交机器输出，不触碰其他会话暂存和改动，也不释放 Chapter 的 claim。

本轮仓内修复和候选验收已完成。默认已装验收仍需处理原构建 31 与回执 32 的差异，本轮授权明确不装机，保留给 Chapter 原 jobs/装机流程；不新建任务或自动重试循环。用户在本仓 CLI 接手可先用 `chapter jobs --app hydro-mac-oss --active --json` 读原队列，实际已装包与完整回执一致后再用 `chapter sop accept --app hydro-mac-oss --check native_ui --json` 固定复验；本轮不调用该队列的装机、发布或部署动作。

## 本次 delivery-native_ui：测试候选覆盖装机回执（2026-10-17）

本次 owner 为派出者 PID `46771` / `chapter-task:47f9079754034990b331dcff5b72b512`，写前沿此精确身份核对 claims，不另开或释放声明。任务只修本轮 delivery-native_ui；具体文件为 `scripts/test_product.py`、新增 `Tests/test_product_test_receipt.py` 与本节，测试临时目录为 `build/accept/native-ui-receipt-20261017/`。共享资源沿原产品输出锁与 `sim_lane.BuildSlot(wait=0)`；本次只执行并行回归和只读验签，没有实际编译、模拟器、GUI、性能采样、装机、推送、发版、部署或授权变更。保留开工已有 README、旧 handoff、perf、dist、素材、暂存及所有后台。预算 30 分钟，完成条件为查明本次原因、修复回执覆盖、通过必要回归并本地提交，正式原生验收仍由原 jobs 固定脚本复验。

本次原日志 `/Users/tianli/Library/Application Support/app-sop/workbench/logs/3376aaf34f5649e1b7f413549c5b0adf.log` 指向 `perf/acceptance/run-x2a9enxp/native_ui.detail.json`，错误明确为 `ValueError: Product/receipt mismatch (build): expected 38, found 37`。其 raw 为 `perf/acceptance/native_ui-bfed14c8c6e14df99aeead031ed36930/raw.json`，detail 记录 SHA256 `0a159fcb4965b23065a91cdbd0290f11d2dc1c42004dcc706157cbecc9836cbe`；实际 UI 尚未启动。此次与前文的 (31)/(32) 不同：既有快装流程已成功安装 (37)，随后测试入口又构建 (38)，把全局 `perf/build-receipt.json` 覆盖成候选回执，导致已装验收再次失败。

实读已装为 1.0.1 (37)，主程序 SHA256 `b3b81eb5f7fe41f70b1f8b790384f05330417420964f0a3a91db57694fd78bfe`；当前默认回执为 (38)，主程序 SHA256 `efe5b6c4d47dd4db25583c265b96b22e3943408f012178d2fbb0bdc4c0d4e4c9`，回执文件 SHA256 `6e7dd242f28a86c42fb4447b893e84e26e88db59758014e534d09b5f47d10637`。原装机的真实回执保存在 `build/local-fast-_rqv4vxi/build-receipt.json`，SHA256 `12f789763c18906199867ce2dbe7ecadb1a027e6ac17a422f4c68ae111d068e6`，与 installed-proof 保存的 SHA 一致；两份回执的来源 files 映射逐项相同，说明本次默认回执变化来自测试另建候选。没有将归档回执复制回全局路径，没有重写旧产物来源或制造新通过。

修复后的测试入口使用原 `build.sh` 生成自包含 ad-hoc 候选 `build/水利工具箱.app`，由原 `app_sop.build_receipt()` 围绕真实构建生成独立 `build/accept/product-test/build-receipt.json`；不再写装机使用的 `perf/build-receipt.json` 或 `build/release/`，不为测试调用 prepare_release 的签名、公证和发行打包阶段。缓存仍须通过原完整 verifier，新增/变更源码或二进制不匹配仍会重建，来源集合未收窄。测试候选子进程不继承描述已装包的 `SOP_BUILD_CURRENT` / `SOP_CODE_BINDING_SHA256`，改为按显式候选和候选回执调用原 verifier；固定已装 native_ui 的 Chapter 环境和真实版本、SHA、图标、签名检查保持原样。产品输出锁保留；实际编译才占共享 BuildSlot，锁/槽忙及 builder 的 75 原样返回，断言和业务失败不改判 75。

必要验证：

- `PYTHONDONTWRITEBYTECODE=1 /Users/tianli/Dev/.venv/bin/python -m pytest -n auto -p no:cacheprovider --basetemp=build/accept/native-ui-receipt-20261017/pytest Tests/test_product_test_receipt.py Tests/test_native_ui_acceptance.py Tests/test_delivery_acceptance.py -q`：46 passed，32.61 秒。新增用例使用临时替身包和受控编译夹具，实际调用 Chapter 原 receipt producer/verifier，证明构建候选、缓存复用、源码新增/变化、二进制缺失/变化、构建及检查错误、75、输出锁的行为与装机/发行回执不变；已有用例继续证明原生验收拒绝真实版本/产物/签名差异。这是脚本回归，不能冒充实际产品编译或原生界面通过。首次 pytest 因 basetemp 父目录不存在而未启动，补齐目录后的上述完整执行通过。
- 两个新增/修改 Python 文件通过 AST 语法检查，`git diff --check` 通过；实际已装包 `codesign --verify --deep --strict` 退出 0。结束前读回默认回执 SHA、已装构建号和主程序 SHA 与上述开工值相同，没有启动本人 App 或修改机器验收证据。

现存 (37)/(38) 差异仍需 Chapter 既有独立装机流程消除；此次对构建脚本的修改也须纳入下一次真实构建，不能把旧包标为当前源码。按本轮明确禁止装机的边界，未执行装机或重复相同原因的固定失败验收。CLI 接手可先运行 `chapter sop verify-build-receipt --app hydro-mac-oss --artifact '/Applications/水利工具箱.app' --json`；Chapter 进入原装机阶段后，产品已有入口为 `PYTHONDONTWRITEBYTECODE=1 /Users/tianli/Dev/.venv/bin/python scripts/build-local.py --install`，实际对齐后原 jobs 自动复验，必要单项诊断仍为 `chapter sop accept --app hydro-mac-oss --check native_ui --json`。本次不创建替代队列、不调用会扩大范围的 delivery/resume，也不新增本人决策。

本地提交限定本轮三个文件，保留其他会话改动、暂存和 Chapter 原声明；推送交派出者处理，未推送不作为阻塞。当前完成的是仓内根因修复与回归，正式 delivery-native_ui 尚未通过，缺口仅为上述实际装机与回执对齐。
