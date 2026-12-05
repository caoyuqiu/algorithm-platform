package com.algojudge.server.problem.mapper;

import com.algojudge.server.problem.entity.Problem;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

@Mapper
public interface ProblemMapper extends BaseMapper<Problem> {

    @Select("SELECT IFNULL(MAX(problem_no), 1000) FROM problems")
    Integer selectMaxProblemNo();
}
