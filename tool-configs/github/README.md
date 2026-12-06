# GitHub Ruleset 模板

两份仓库级分支 Ruleset 同时覆盖 `main` 和 `master`，默认均为 `disabled`。规则由 GitHub 原生执行。

- [main-master-branch-protection.ruleset.json](main-master-branch-protection.ruleset.json) 要求所有人通过 PR 更新分支，禁止强推和删除，绕过名单为空。
- [main-master-pr-approval.ruleset.json](main-master-pr-approval.ruleset.json) 统一要求一票有效审批，包括自动化发起的 PR。在新提交改变变更内容时撤销过期审批。仓库所有者本人在合并 PR 时可以选择绕过该规则。由其他人合并时仍需一票有效审批，包括所有者发起的 PR。绕过记录和 PR 审批票数分别记录。分支保护 Ruleset 继续适用于所有人。[GitHub 原生审批规则](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-a-pull-request-before-merging) · [GitHub Ruleset 叠加规则](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets#about-rule-layering)

审批模板中的 `bypass_actors[0].actor_id` 是待填写项。导入前，确认目标仓库 `.owner.type` 为 `User`，将 `null` 替换成 `.owner.id` 的数值。这个用户 ID 将绕过权限限定在仓库所有者账号。仓库转移后需重新核对该 ID。组织拥有的仓库需要另行确定授权对象。[GitHub 仓库 API](https://docs.github.com/en/rest/repos/repos#get-a-repository) · [GitHub Ruleset API](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset)

GitHub 的原生 PR 规则要求变更关联 PR。在文档描述的条件下，内容与 GitHub 生成结果完全匹配的本地 PR 合并提交仍可能通过推送更新分支。[GitHub PR 规则](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-a-pull-request-before-merging)
