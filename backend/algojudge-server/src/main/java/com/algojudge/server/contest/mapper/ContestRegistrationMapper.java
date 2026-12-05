package com.algojudge.server.contest.mapper;

import com.algojudge.server.contest.entity.ContestRegistration;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface ContestRegistrationMapper extends BaseMapper<ContestRegistration> {
}
