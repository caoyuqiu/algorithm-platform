package com.algojudge.judge.mapper;

import com.algojudge.judge.entity.Submission;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Update;

@Mapper
public interface SubmissionMapper extends BaseMapper<Submission> {

    @Update("UPDATE submissions SET status='JUDGING', judge_worker=#{worker} " +
            "WHERE id=#{id} AND status IN ('PENDING','QUEUED')")
    int markJudging(@Param("id") Long id, @Param("worker") String worker);
}
