# Notification CLI

基于 CASP SDK 的消息发送命令行工具。

## 构建

```bash
cd notification-cli
mvn clean package
```

生成的可执行 JAR: `target/notification-cli-1.0.0-jar-with-dependencies.jar`

## 配置

编辑 `config.yaml`:

```yaml
app:
  base-url: "https://your-api-base-url"
  app-id: "your-app-id"
  app-secret: "your-app-secret"
```

或通过命令行参数覆盖。

## 使用方法

```bash
java -jar target/notification-cli-1.0.0-jar-with-dependencies.jar <command> [options]
```

### 全局参数

| 参数 | 简写 | 描述 |
|------|------|------|
| `--config` | `-c` | 配置文件路径，默认 `config.yaml` |
| `--base-url` | | API Base URL |
| `--app-id` | | 应用ID |
| `--app-secret` | | 应用密钥 |

### send 发送消息

```bash
java -jar notification-cli.jar send \
  -C "消息内容" \
  -t "20240001,20240002" \
  -s "消息主题" \
  -T 0
```

| 参数 | 简写 | 必填 | 描述 |
|------|------|------|------|
| `--content` | `-C` | 是 | 消息内容 |
| `--user-ids` | `-t` | 是 | 接收人用户ID，逗号分隔 |
| `--subject` | `-s` | 否 | 消息主题 |
| `--send-type` | `-T` | 否 | 发送类型，默认 0 |
| `--msg-type` | `-m` | 否 | 消息类型，默认 0 |
| `--expired-time` | | 否 | 必读消息截止时间 (yyyy-MM-dd HH:mm:ss) |
| `--pc-url` | | 否 | PC端点击跳转URL |
| `--mobile-url` | | 否 | 移动端点击跳转URL |
| `--url-desc` | | 否 | 链接描述 |
| `--wx-send-type` | | 否 | 微信消息类型 (sendType=5时) |
| `--json` | | 否 | JSON格式输出 |

#### sendType 发送类型

| 值 | 描述 |
|----|------|
| 0 | PC门户+移动校园同时(默认) |
| 1 | 只发PC门户 |
| 2 | 只发移动校园 |
| 3 | 邮件 |
| 4 | 短信 |
| 5 | 微信企业号 |
| 6 | 钉钉 |
| 7 | 微信服务号 |
| 8 | 华为WeLink |

#### msgType 消息类型

| 值 | 描述 |
|----|------|
| 0 | 普通消息(默认) |
| 1 | 必读消息(需配合 --expired-time) |
| 2 | 验证码 |

#### wxSendType 微信消息类型 (sendType=5时)

| 值 | 描述 |
|----|------|
| text | 文本消息(默认) |
| textcard | 文本卡片 |
| news | 图文卡片 |
| button | 按钮卡片 |

## 示例

```bash
# 发送简单消息
java -jar notification-cli.jar send -C "Hello World" -t "20240001"

# 发送带主题的消息给多人
java -jar notification-cli.jar send -s "系统通知" -C "这是一条测试消息" -t "20240001,20240002"

# 发送必读消息
java -jar notification-cli.jar send \
  -s "重要通知" \
  -C "请务必阅读此消息" \
  -t "20240001" \
  -m 1 \
  --expired-time "2026-12-31 23:59:59"

# 通过命令行指定配置
java -jar notification-cli.jar \
  --base-url "https://api.example.com" \
  --app-id "my-app" \
  --app-secret "secret" \
  send -C "Test" -t "20240001"

# JSON格式输出
java -jar notification-cli.jar send -C "Test" -t "20240001" --json
```