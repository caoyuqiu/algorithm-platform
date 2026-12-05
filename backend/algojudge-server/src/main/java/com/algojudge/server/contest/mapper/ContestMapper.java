package com.algojudge.server.contest.mapper;

import com.algojudge.server.contest.entity.Contest;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

import java.time.LocalDateTime;

@Mapper
public interface ContestMapper extends BaseMapper<Contest> {

    /** 数据库当前时间，用于把比赛时间对齐到提交记录使用的时钟。 */
    @Select("SELECT NOW(3)")
    LocalDateTime selectDbNow();
}
