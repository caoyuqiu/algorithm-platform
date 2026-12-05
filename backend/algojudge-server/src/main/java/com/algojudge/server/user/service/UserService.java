package com.algojudge.server.user.service;

import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.user.dto.ChangeEmailRequest;
import com.algojudge.server.user.dto.ChangePasswordRequest;
import com.algojudge.server.user.dto.ChangePhoneRequest;
import com.algojudge.server.user.dto.PublicUserResponse;
import com.algojudge.server.user.dto.UpdateProfileRequest;
import com.algojudge.server.user.dto.UserResponse;
import com.algojudge.server.user.entity.User;
import com.algojudge.server.user.mapper.UserMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Locale;

@Service
@RequiredArgsConstructor
public class UserService {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final SmsCodeService smsCodeService;

    public UserResponse me(Long userId) {
        return UserResponse.from(requireUser(userId));
    }

    /** 他人主页展示的公开资料。 */
    public PublicUserResponse publicProfile(Long userId) {
        User user = userMapper.selectById(userId);
        if (user == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "用户不存在");
        }
        return PublicUserResponse.from(user);
    }

    public UserResponse updateProfile(Long userId, UpdateProfileRequest request) {
        User user = requireUser(userId);
        if (request.nickname() != null && !request.nickname().isBlank()) {
            user.setNickname(request.nickname().trim());
        }
        if (request.avatarUrl() != null) {
            user.setAvatarUrl(request.avatarUrl());
        }
        if (request.bio() != null) {
            user.setBio(request.bio().trim().isEmpty() ? null : request.bio().trim());
        }
        if (request.location() != null) {
            user.setLocation(request.location().trim().isEmpty() ? null : request.location().trim());
        }
        if (request.school() != null) {
            user.setSchool(request.school().trim().isEmpty() ? null : request.school().trim());
        }
        if (request.website() != null) {
            user.setWebsite(request.website().trim().isEmpty() ? null : request.website().trim());
        }
        userMapper.updateById(user);
        return UserResponse.from(user);
    }

    @Transactional
    public void changePassword(Long userId, ChangePasswordRequest request) {
        User user = requireUser(userId);
        verifyPassword(user, request.currentPassword());
        if (passwordEncoder.matches(request.newPassword(), user.getPasswordHash())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "新密码不能与当前密码相同");
        }
        User update = new User();
        update.setId(userId);
        update.setPasswordHash(passwordEncoder.encode(request.newPassword()));
        userMapper.updateById(update);
    }

    /** 项目暂未接入邮件服务，改邮箱只校验当前密码、格式与唯一性。 */
    @Transactional
    public UserResponse changeEmail(Long userId, ChangeEmailRequest request) {
        User user = requireUser(userId);
        verifyPassword(user, request.currentPassword());
        String email = request.email().trim().toLowerCase(Locale.ROOT);
        if (email.equalsIgnoreCase(user.getEmail())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "新邮箱不能与当前邮箱相同");
        }
        boolean taken = userMapper.exists(new LambdaQueryWrapper<User>()
                .eq(User::getEmail, email)
                .ne(User::getId, userId));
        if (taken) {
            throw new BizException(ErrorCode.EMAIL_TAKEN);
        }
        User update = new User();
        update.setId(userId);
        update.setEmail(email);
        userMapper.updateById(update);
        return me(userId);
    }

    /** 换绑手机号：校验当前密码 + 新手机号短信验证码（场景 change-phone）。 */
    @Transactional
    public UserResponse changePhone(Long userId, ChangePhoneRequest request) {
        User user = requireUser(userId);
        verifyPassword(user, request.currentPassword());
        String phone = request.phone().trim();
        if (phone.equals(user.getPhone())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "新手机号不能与当前手机号相同");
        }
        // 先查唯一性再核销验证码，避免验证码被无效消费
        boolean taken = userMapper.exists(new LambdaQueryWrapper<User>()
                .eq(User::getPhone, phone)
                .ne(User::getId, userId));
        if (taken) {
            throw new BizException(ErrorCode.PHONE_TAKEN);
        }
        if (!smsCodeService.verify(phone, SmsCodeService.SCENE_CHANGE_PHONE, request.smsCode())) {
            throw new BizException(ErrorCode.SMS_CODE_INVALID);
        }
        User update = new User();
        update.setId(userId);
        update.setPhone(phone);
        userMapper.updateById(update);
        return me(userId);
    }

    private User requireUser(Long userId) {
        User user = userMapper.selectById(userId);
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return user;
    }

    private void verifyPassword(User user, String rawPassword) {
        if (!passwordEncoder.matches(rawPassword, user.getPasswordHash())) {
            throw new BizException(ErrorCode.PASSWORD_INVALID);
        }
    }
}
