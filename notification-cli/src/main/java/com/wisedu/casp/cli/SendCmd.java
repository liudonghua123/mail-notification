package com.wisedu.casp.cli;

import com.wisedu.casp.sdk.api.mc.ReceiverDto;
import com.wisedu.casp.sdk.api.mc.SendMsgRequest;
import com.wisedu.casp.sdk.api.mc.SendMsgResponse;
import com.wisedu.casp.sdk.core.Client;
import com.wisedu.casp.sdk.core.DefaultClient;
import com.wisedu.casp.sdk.core.MemoryTokenStore;
import com.wisedu.casp.sdk.core.TokenStore;
import picocli.CommandLine.Command;
import picocli.CommandLine.Option;
import picocli.CommandLine.Mixin;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;

@Command(name = "send", description = "Send a message")
public class SendCmd implements Callable<Integer> {

    @Mixin
    private CommonOptions commonOptions;

    @Option(names = {"-s", "--subject"}, description = "Message subject")
    private String subject;

    @Option(names = {"-C", "--content"}, description = "Message content", required = true)
    private String content;

    @Option(names = {"-t", "--user-ids"}, description = "Recipient user IDs (comma-separated)", required = true)
    private String userIds;

    @Option(names = {"-T", "--send-type"}, description = "Send type: 0=PC+Mobile, 1=PC only, 2=Mobile only, 3=Email, 4=SMS, 5=WeChat, 6=DingTalk, 7=WeChatService, 8=WeLink", defaultValue = "0")
    private String sendType;

    @Option(names = {"-m", "--msg-type"}, description = "Message type: 0=Normal, 1=MustRead, 2=Verification", defaultValue = "0")
    private String msgType;

    @Option(names = {"--expired-time"}, description = "Expired time for must-read messages (yyyy-MM-dd HH:mm:ss)")
    private String expiredTime;

    @Option(names = {"--pc-url"}, description = "PC click URL")
    private String pcUrl;

    @Option(names = {"--mobile-url"}, description = "Mobile click URL")
    private String mobileUrl;

    @Option(names = {"--url-desc"}, description = "URL description")
    private String urlDesc;

    @Option(names = {"--wx-send-type"}, description = "WeChat message type: text/textcard/news/button (for sendType=5)")
    private String wxSendType;

    @Option(names = {"--json"}, description = "Output JSON format")
    private boolean jsonOutput;

    public SendCmd() {
    }

    public SendCmd(NotificationCli cli) {
        this.commonOptions = cli.getCommonOptions();
    }

    @Override
    public Integer call() throws Exception {
        // Load config file
        File configFile = commonOptions.getConfigFile();
        if (configFile == null || !configFile.exists()) {
            configFile = new File("config.yaml");
        }
        CommonOptions.AppConfig cfg = loadConfig(configFile);

        // Merge with command line options
        String url = resolve(commonOptions.getBaseUrl(), cfg.baseUrl);
        String id = resolve(commonOptions.getAppId(), cfg.appId);
        String secret = resolve(commonOptions.getAppSecret(), cfg.appSecret);

        if (url == null || url.isEmpty()) {
            System.err.println("Error: base-url is required. Set via --base-url or in config file.");
            return 1;
        }
        if (id == null || id.isEmpty()) {
            System.err.println("Error: app-id is required. Set via --app-id or in config file.");
            return 1;
        }
        if (secret == null || secret.isEmpty()) {
            System.err.println("Error: app-secret is required. Set via --app-secret or in config file.");
            return 1;
        }

        // Build client
        Client tempClient = new DefaultClient(url, id, secret, null);
        TokenStore tokenStore = new MemoryTokenStore(tempClient);
        Client client = new DefaultClient(url, id, secret, tokenStore);

        // Build request
        SendMsgRequest request = new SendMsgRequest();
        request.setSubject(subject);
        request.setContent(content);
        request.setSendType(sendType);
        request.setMsgType(msgType);
        request.setExpiredTime(expiredTime);
        request.setPcUrl(pcUrl);
        request.setMobileUrl(mobileUrl);
        request.setUrlDesc(urlDesc);
        request.setWxSendType(wxSendType);

        // Parse receivers
        List<ReceiverDto> receivers = new ArrayList<>();
        for (String uid : userIds.split(",")) {
            String trimmed = uid.trim();
            if (!trimmed.isEmpty()) {
                ReceiverDto r = new ReceiverDto();
                r.setUserId(trimmed);
                receivers.add(r);
            }
        }
        if (receivers.isEmpty()) {
            System.err.println("Error: at least one receiver is required");
            return 1;
        }
        request.setReceivers(receivers);
        request.setReceiverType("1");

        // Execute
        SendMsgResponse response = client.execute(request);

        if (jsonOutput) {
            System.out.println("{\"status\":" + response.getStatus() + "," +
                "\"msg\":\"" + escapeJson(response.getMsg()) + "\"," +
                "\"msgId\":\"" + escapeJson(response.getMsgId()) + "\"}");
        } else {
            if (response.isSuccess()) {
                System.out.println("SUCCESS: Message sent, msgId=" + response.getMsgId());
            } else {
                System.err.println("FAILED: status=" + response.getStatus() + ", msg=" + response.getMsg() + ", msgId=" + response.getMsgId());
                return 1;
            }
        }
        return 0;
    }

    private String resolve(String cmdVal, String configVal) {
        if (cmdVal != null && !cmdVal.isEmpty()) return cmdVal;
        return configVal;
    }

    private CommonOptions.AppConfig loadConfig(File file) {
        CommonOptions.AppConfig cfg = new CommonOptions.AppConfig();
        if (!file.exists()) return cfg;
        try {
            String content = Files.readString(file.toPath());
            String[] lines = content.split("\n");
            for (String line : lines) {
                line = line.trim();
                if (line.startsWith("base-url:") && line.contains(":")) {
                    String val = line.substring("base-url:".length()).trim();
                    if (!val.isEmpty()) cfg.baseUrl = val;
                } else if (line.startsWith("app-id:") && line.contains(":")) {
                    String val = line.substring("app-id:".length()).trim();
                    if (!val.isEmpty()) cfg.appId = val;
                } else if (line.startsWith("app-secret:") && line.contains(":")) {
                    String val = line.substring("app-secret:".length()).trim();
                    if (!val.isEmpty()) cfg.appSecret = val;
                }
            }
        } catch (IOException ignored) {}
        return cfg;
    }

    private String escapeJson(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "\\r");
    }
}