package com.algojudge.common.enums;

/**
 * 判题支持的语言及其编译/运行命令。
 *
 * <p>命令在判题容器的 /work 目录下执行；编译产物统一命名为 Main。
 * 运行命令中的 {@code {maxHeapMb}} 由题目内存限制换算后替换，仅 Java 使用。
 */
public enum Language {

    C("C", "C17", "Main.c",
            "gcc -O2 -std=c17 -pipe -o Main Main.c",
            "./Main", 1.0),

    CPP("CPP", "C++17", "Main.cpp",
            "g++ -O2 -std=c++17 -pipe -o Main Main.cpp",
            "./Main", 1.0),

    JAVA("JAVA", "Java 17", "Main.java",
            "javac -encoding UTF-8 Main.java",
            "java -Xmx{maxHeapMb}m -XX:+UseSerialGC -cp . Main", 2.0),

    PYTHON("PYTHON", "Python 3.12", "Main.py",
            "python3 -m py_compile Main.py",
            "python3 Main.py", 3.0);

    private final String code;
    private final String displayName;
    private final String sourceFileName;
    private final String compileCommand;
    private final String runCommand;
    private final double timeMultiplier;

    Language(String code, String displayName, String sourceFileName,
             String compileCommand, String runCommand, double timeMultiplier) {
        this.code = code;
        this.displayName = displayName;
        this.sourceFileName = sourceFileName;
        this.compileCommand = compileCommand;
        this.runCommand = runCommand;
        this.timeMultiplier = timeMultiplier;
    }

    public String getCode() {
        return code;
    }

    public String getDisplayName() {
        return displayName;
    }

    public String getSourceFileName() {
        return sourceFileName;
    }

    public String getCompileCommand() {
        return compileCommand;
    }

    /** 墙钟时限的语言放大系数：JVM 冷启动与解释器启动需要额外余量。 */
    public double getTimeMultiplier() {
        return timeMultiplier;
    }

    /** 按题目内存限制换算 JVM 堆上限，扣除 JVM 自身开销。 */
    public int heapMbFor(int memoryLimitMb) {
        return Math.max(32, (int) (memoryLimitMb * 0.7));
    }

    /** 按题目内存限制生成运行命令。heap 取容器内存的 70% 左右由调用方计算。 */
    public String buildRunCommand(int maxHeapMb) {
        return runCommand.replace("{maxHeapMb}", String.valueOf(maxHeapMb));
    }

    public static Language fromCode(String code) {
        if (code == null) {
            throw new IllegalArgumentException("language 不能为空");
        }
        for (Language language : values()) {
            if (language.code.equalsIgnoreCase(code)) {
                return language;
            }
        }
        throw new IllegalArgumentException("不支持的语言: " + code);
    }
}
