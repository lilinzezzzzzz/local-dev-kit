# GitHub Ruleset 模板

两份仓库级分支 Ruleset 都覆盖 `main` 和 `master`，导入时的初始状态均为 `disabled`。请在导入后按仓库的合并流程启用所需规则。[GitHub Ruleset 导入与编辑](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository)

## 个人仓库的常规流程

1. 在仓库的 **Settings → Rulesets** 中导入分支保护模板，只将 `Protect main and master` 设为 **Active**。确认已启用 **Require a pull request before merging**，且 `required_approving_review_count` 为 `0`。该模板禁止强推和删除目标分支，绕过名单 `bypass_actors` 为空。[分支保护模板](main-master-branch-protection.ruleset.json)
2. 如果仓库已启用 `Require PR approval for main and master`，将它设为 **Disabled**。同时启用两条规则时，GitHub 会采用更严格的一票审批要求。其他匹配的 Ruleset 或分支保护也可能叠加审批门槛。[GitHub Ruleset 叠加规则](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets#about-rule-layering)
3. 更新 `main` 或 `master` 时仍先开 PR。PR 满足其余合并条件后，由仓库所有者或具备合并权限的协作者在 GitHub 上手动点击 **Merge**，所需审批数为 `0`。如需在仓库层面关闭自动合并，可在 **Settings → General → Pull Requests** 取消 **Allow auto-merge**。[GitHub PR 合并](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request) · [GitHub 自动合并设置](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-auto-merge-for-pull-requests-in-your-repository)

## 需要独立审批时

仅在确实需要另一位具备写权限的人审批时，才额外启用 `Require PR approval for main and master`。它将 `required_approving_review_count` 设为 `1`，并在新提交改变 PR 内容时撤销过期审批。这也适用于仓库所有者或自动化发起的 PR。分支保护规则继续生效。[可选审批模板](main-master-pr-approval.ruleset.json) · [GitHub 原生审批规则](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-a-pull-request-before-merging)

审批模板预留了仅限仓库所有者合并 PR 时使用的绕过权限。若允许这一例外，导入前确认目标仓库的 `.owner.type` 为 `User`，并将 `bypass_actors[0].actor_id` 的 `null` 替换为 `.owner.id` 的数值。仓库转移后重新核对该 ID。若要求每次合并都必须有独立审批，导入前将审批模板的 `bypass_actors` 设为 `[]`。组织仓库如需例外，应按组织权限另行配置。[GitHub 仓库 API](https://docs.github.com/en/rest/repos/repos#get-a-repository) · [GitHub Ruleset API](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset)

GitHub 的原生 PR 规则要求变更关联 PR。启用撤销过期审批或要求最近一次推送获批时，手工创建的本地 PR 合并提交只有在内容与 GitHub 生成的合并结果完全一致时，才可能通过推送更新分支。[GitHub PR 规则](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-a-pull-request-before-merging)
