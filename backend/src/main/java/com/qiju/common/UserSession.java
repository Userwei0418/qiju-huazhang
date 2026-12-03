package com.qiju.common;

public record UserSession(Long id, String username, String nickname, String role, String inviteCode) {
    public static UserSession defaultScholar() {
        return new UserSession(2L, "zwww", "守灯筑客·Zwww", "USER", "QIJU2026");
    }
}
