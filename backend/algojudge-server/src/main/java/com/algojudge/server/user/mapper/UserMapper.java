package com.algojudge.server.user.mapper;

import com.algojudge.server.user.entity.User;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Update;

@Mapper
public interface UserMapper extends BaseMapper<User> {

    @Update("UPDATE users SET submit_count = submit_count + 1 WHERE id = #{userId}")
    int incrementSubmitCount(@Param("userId") Long userId);
}
