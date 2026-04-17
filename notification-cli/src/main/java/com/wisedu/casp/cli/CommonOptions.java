package com.wisedu.casp.cli;

import picocli.CommandLine.Option;

import java.io.File;

public class CommonOptions {

    @Option(names = {"-c", "--config"}, description = "Config file path", defaultValue = "config.yaml")
    private File configFile;

    @Option(names = {"--base-url"}, description = "Base URL of the API")
    private String baseUrl;

    @Option(names = {"--app-id"}, description = "App ID")
    private String appId;

    @Option(names = {"--app-secret"}, description = "App Secret")
    private String appSecret;

    public File getConfigFile() { return configFile; }
    public String getBaseUrl() { return baseUrl; }
    public String getAppId() { return appId; }
    public String getAppSecret() { return appSecret; }

    public void setConfigFile(File configFile) { this.configFile = configFile; }
    public void setBaseUrl(String baseUrl) { this.baseUrl = baseUrl; }
    public void setAppId(String appId) { this.appId = appId; }
    public void setAppSecret(String appSecret) { this.appSecret = appSecret; }

    static class AppConfig {
        String baseUrl = "";
        String appId = "";
        String appSecret = "";
    }
}