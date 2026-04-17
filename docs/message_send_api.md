# 消息发送接口 2.0

> 源: https://openapi.wisedu.com/openapi/open/message/api/send.html
> SDK: casp-sdk-java_20260114.jar
> 接口路径: POST /mp/restful/v2/message/send

## 认证方式

- **Token 获取**: `GET /token/gateway/accessToken`
  - Header: `appId` + `appSecret`
  - 响应: `{"status": 200, "accessToken": "xxx", "expiresIn": 7200}`

- **请求头**: `appId` + `accessToken`
- **请求体 sign**: `MD5(accessToken + 第一个 receivers 的 userId)` 的 32位小写 MD5
  ```python
  sign = hashlib.md5((access_token + first_user_id).encode()).hexdigest()
  ```

---

## SendMsgRequest 请求参数

| 字段名 | 参数名 | 必填 | 类型 | 描述 |
|--------|--------|------|------|------|
| 签名 | sign | M | String | (accessToken + 第一个 receivers.userId) 的 32位小写 MD5，无则忽略 |
| 消息类型 | msgType | O | String | 0=普通消息(默认), 1=必读消息, 2=验证码(不入收件箱) |
| 截止时间 | expiredTime | *M | String | msgType=1 时必填，格式 yyyy-MM-dd HH:mm:ss |
| 消息主题 | subject | O | String | 消息主题 |
| 消息内容 | content | M | String | 消息内容 |
| 链接描述 | urlDesc | O | String(1024) | 中文算3个字符 |
| PC链接 | pcUrl | O | String(2048) | pc端点击跳转URL |
| 手机链接 | mobileUrl | O | String(2048) | 移动端点击跳转URL |
| 发送类型 | sendType | O | String | 见下方 SendType 常量 |
| 微信消息类型 | wxSendType | O | String | sendType=5 时生效: text/textcard/news/button |
| 钉钉消息类型 | dingSendType | O | String | sendType=6 时生效: text/action_card/link/markdown |
| 今日校园类型 | campusSendType | O | String | push=push消息 |
| 接收者类型 | receiverType | O | String | 1=用户(默认), 2=用户组, 3=部门 |
| 接收人列表 | receivers | *M | List&lt;ReceiverDto&gt; | receiverType=1 时必填 |
| 用户组ID列表 | groups | *M | List&lt;String&gt; | receiverType=2 时必填 |
| 部门ID列表 | departments | *M | List&lt;String&gt; | receiverType=3 时必填 |
| 企业微信图片 | qyWeChatImgUrl | *M | String(2048) | 企业微信图文消息时必填 |
| 钉钉图片 | dingTalkImgUrl | *M | String(2048) | 钉钉图文/链接消息时必填 |
| 邮件抄送密送 | isMailCopy | O | int | 1=开启(发送类型只能为邮件), 0=关闭 |
| 抄送人 | cc | O | List&lt;ReceiverDto&gt; | 需开启 isMailCopy |
| 密送 | bcc | O | List&lt;ReceiverDto&gt; | 需开启 isMailCopy |
| 附件ID | attachments | O | List&lt;String(32)&gt; | 见附件上传接口 |
| 指定通道 | sendChannels | O | Set&lt;String&gt; | getEnableChannelByType 获取的 wid |
| 额外参数 | extParams | O | Map&lt;String,String&gt; | 透传给通道的参数 |
| 机构类型 | orgAndGroupObjectScope | O | int | 1=校内, 2=校外 |

**M=必填, O=可选, *M=条件必填**

---

## ReceiverDto 对象

| 字段名 | 参数名 | 必填 | 类型 | 描述 |
|--------|--------|------|------|------|
| 用户ID | userId | M | String(128) | 职工号或学号 |
| 手机号 | mobile | O | String(20) | 手机号 |
| 邮箱 | email | O | String(300) | 邮箱地址 |
| 对象范围 | objectScope | O | String | 1=校内, 2=校外 |

---

## SendMsgResponse 响应结构

```json
{
  "status": 200,
  "msg": "成功",
  "msgId": "消息ID"
}
```

- `status == 200` 时表示成功
- `isSuccess()` 方法返回 boolean

---

## SendType 常量

| 值 | 常量 | 描述 |
|----|------|------|
| 0 | PORTAL_CAMPUS_DAILY | PC门户+移动校园同时(默认) |
| 1 | PORTAL_ONLY | 只发PC门户 |
| 2 | CAMPUS_DAILY_ONLY | 只发移动校园 |
| 3 | EMAIL | 邮件 |
| 4 | SMS | 短信 |
| 5 | WECHAT_ENTERPRISE | 微信企业号 |
| 6 | DING_ENTERPRISE | 钉钉 |
| 7 | WECHAT_SERVICE | 微信服务号 |
| 8 | WELINK | 华为welink |

## MsgType 常量

| 值 | 常量 | 描述 |
|----|------|------|
| 0 | COMMON | 普通消息(默认) |
| 1 | MUST | 必读消息 |
| 2 | VERIFICATION_CODE | 验证码 |

## ReceiverType 常量

| 值 | 常量 | 描述 |
|----|------|------|
| 1 | USER | 用户(默认) |
| 2 | GROUP | 用户组 |
| 3 | ORG | 部门 |

## WxSendType 常量 (微信企业号)

| 值 | 描述 |
|----|------|
| text | 文本消息(默认) |
| textcard | 文本卡片 |
| news | 图文卡片(需qyWeChatImgUrl) |
| button | 按钮卡片 |

## DingSendType 常量 (钉钉)

| 值 | 描述 |
|----|------|
| text | 文本消息(默认) |
| action_card | 文本卡片 |
| image_news | 图文消息(需dingTalkImgUrl) |
| link | 链接消息(需dingTalkImgUrl) |
| markdown | Markdown格式 |

## 通道选择优先级

用户指定的通道 > 应用设定的模板通道 > 接口传参通道 > 应用设定的默认通道 > 系统设定的全局通道

---

## SDK 使用示例

```java
// 初始化客户端
Client client = new DefaultClient(baseUrl, appId, appSecret, new MemoryTokenStore());

// 构造请求
SendMsgRequest request = new SendMsgRequest();
request.setSubject("消息主题");
request.setContent("消息内容");

ReceiverDto receiver = new ReceiverDto();
receiver.setUserId("20240001");
request.setReceivers(Collections.singletonList(receiver));

// 发送
SendMsgResponse response = client.execute(request);

if (response.isSuccess()) {
    System.out.println("发送成功, msgId=" + response.getMsgId());
} else {
    System.out.println("发送失败: " + response.getMsg());
}
```