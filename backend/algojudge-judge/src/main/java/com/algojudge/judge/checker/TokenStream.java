package com.algojudge.judge.checker;

import java.util.ArrayList;
import java.util.List;

/**
 * 按空白切分输出，并记录每个 token 所在行号。
 *
 * <p>行号只用于给出"第几行不一致"的提示，不参与比较。
 */
final class TokenStream {

    private final List<String> tokens = new ArrayList<>();
    private final List<Integer> lines = new ArrayList<>();

    static TokenStream of(String text) {
        TokenStream stream = new TokenStream();
        String normalized = text.replace("\r\n", "\n").replace('\r', '\n');
        String[] rawLines = normalized.split("\n", -1);
        for (int i = 0; i < rawLines.length; i++) {
            for (String token : rawLines[i].trim().split("\\s+")) {
                if (!token.isEmpty()) {
                    stream.tokens.add(token);
                    stream.lines.add(i + 1);
                }
            }
        }
        return stream;
    }

    int size() {
        return tokens.size();
    }

    String get(int index) {
        return tokens.get(index);
    }

    /** token 不存在时返回最后一行，用于 token 数量不一致的提示。 */
    int lineOf(int index) {
        if (tokens.isEmpty()) {
            return 1;
        }
        return lines.get(Math.min(index, tokens.size() - 1));
    }
}
