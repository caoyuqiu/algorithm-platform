package com.algojudge.server.user.dto;

/** 前端启动时探测系统是否已完成初始化，决定进引导页还是首页。 */
public record BootstrapStatusResponse(
        boolean initialized,
        boolean registrationEnabled
) {
}
