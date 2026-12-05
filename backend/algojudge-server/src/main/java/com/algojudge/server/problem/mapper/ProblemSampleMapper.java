package com.algojudge.server.problem.mapper;

import com.algojudge.server.problem.entity.ProblemSample;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface ProblemSampleMapper extends BaseMapper<ProblemSample> {
}
