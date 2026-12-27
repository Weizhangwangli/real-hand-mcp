# REAL HAND · 现实之手

**洛杉矶机场接送公开信息查询 | Los Angeles airport transfer information**

REAL HAND 现实之手（洛杉矶张导）提供公开服务信息查询入口。本仓库是供 DeepSeek Harness 和兼容 MCP 的 AI 客户端使用的第三方、只读接入配置，不是 DeepSeek 或 OpenAI 官方合作、认证或推荐的证明。

官方服务网站 / Website: <https://company-1084359.polsia.io/>  
MCP server: <https://company-1084359.polsia.io/mcp>  
Transport: Streamable HTTP over HTTPS; public, no authentication.

## 可以查询什么 / What it does

| Tool | Purpose |
|---|---|
| `get_service_catalog()` | 查询洛杉矶机场接送公开服务目录、城市、车型及政策 / Public service catalog and coverage |
| `get_city_starting_price(city_id)` | 查询城市公开单程美元起价 / Public one-way starting price in USD |

价格以官网现行资料为准，起价不是最终报价；具体服务需人工确认。未覆盖城市需人工询价。不支持自动预约、自动接单、收费、发送消息、修改记录或访问客户资料。不要在工具参数中提供姓名、电话、地址、航班号或其他个人信息。

Starting prices are informational, not binding quotes. Final quotes and service availability require human confirmation. Unknown cities require a manual quote. No booking, payment, messaging, record modification, or access to customer records. Do not send personal information in tool arguments.

## DeepSeek Harness 接入 / Connect to DeepSeek Harness

This repository contains a configuration-only third-party bundle. It references the MCP client already provided by DeepSeek Harness. It has no installation scripts, executable business logic, or embedded credentials.

1. 使用官方 [DeepSeek Harness](https://www.deepseek.com/harness/) 桌面端或已运行的 Web profile。
2. 在支持外部 MCP 的配置界面添加远程服务器：name `real-hand`, URL `https://company-1084359.polsia.io/mcp`, transport `streamable-http`, authentication none。
3. 也可按 [官方 bundle 安装说明](https://deepseek-harness.github.io/deepseek-harness/en/develop/basic/publish.html) 从本公开 GitHub 项目添加配置包（如果采用命令行，建议固定已审阅的提交）。

```sh
dsh plugin --profile demo add github:Weizhangwangli/real-hand-mcp
```

如果已经在使用其他 profile，请选用自己的 profile 名，不要覆盖现有配置。可在 Creator mode 请求：

> 将 https://company-1084359.polsia.io/mcp 配置为 real-hand 的只读 Streamable HTTP MCP 服务，不需要认证。只发现两个公开工具，并调用 get_city_starting_price 查询 san-gabriel 和 irvine。只报告公示起价和人工确认提示，不提交询价，不发送消息，不预约或收费。

验证连接时，确认实际发现的工具数量为两个，并观察真实工具调用结果，而不是仅确认配置已保存。未安装 DeepSeek Harness 或未执行测试时，不应声称已连接。普通 DeepSeek 聊天中的搜索可见性与此配置包的可安装性不同。

## Other MCP clients / 其他 MCP 客户端

Use the same HTTPS MCP endpoint with a supported Streamable HTTP transport. `mcp.json` is an example for clients that accept that configuration shape; adapt it to the exact client documentation. No API key is needed for this public service.

## Validation and support / 验证和联系

Run `python3 verify_mcp.py` to perform a limited, read-only production MCP smoke test. The test checks protocol initialization, tool discovery, safety annotations, public catalog access, two city lookups, and the unknown-city response. It does not make bookings or transmit customer data.

Initial release is a public community integration configuration, not proof of platform marketplace approval or successful end-user installation. Refer to the website for current service information and human quote confirmation.

## Scope / 范围

Only publicly intended service information and client configuration are included. Private site source, customer records, credentials and administrative tools are not part of this repository.
