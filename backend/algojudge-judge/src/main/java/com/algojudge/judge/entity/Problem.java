package com.algojudge.judge.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;

@Data
@TableName("problems")
public class Problem {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Integer problemNo;
    private String title;
    private Integer timeLimitMs;
    private Integer memoryLimitMb;
    private String scoringMode;
    private String checkerType;
    private BigDecimal floatEps;
    private String status;
}
