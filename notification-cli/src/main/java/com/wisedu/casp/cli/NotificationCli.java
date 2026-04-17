package com.wisedu.casp.cli;

import picocli.CommandLine;
import picocli.CommandLine.Command;
import picocli.CommandLine.Mixin;

import java.util.concurrent.Callable;

@Command(
    name = "notification-cli",
    version = "1.0.0",
    description = "CASP Message Send CLI",
    mixinStandardHelpOptions = true
)
public class NotificationCli implements Callable<Integer> {

    @Mixin
    private CommonOptions commonOptions;

    public static void main(String[] args) {
        NotificationCli cli = new NotificationCli();
        int exitCode = new CommandLine(cli)
            .addSubcommand("send", new CommandLine(new SendCmd(cli)))
            .addSubcommand("help", new CommandLine(new picocli.CommandLine.HelpCommand()))
            .execute(args);
        System.exit(exitCode);
    }

    @Override
    public Integer call() {
        new CommandLine(this).usage(System.out);
        return 0;
    }

    public CommonOptions getCommonOptions() {
        return commonOptions;
    }
}