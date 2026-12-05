package com.algojudge.server.problem.mapper;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

@Mapper
public interface ProblemNavMapper {

    @Select("""
            SELECT problem_no AS problemNo, title FROM problems
            WHERE status = 'PUBLISHED' AND problem_no < #{problemNo}
            ORDER BY problem_no DESC LIMIT 1
            """)
    ProblemNavRow selectPrev(@Param("problemNo") int problemNo);

    @Select("""
            SELECT problem_no AS problemNo, title FROM problems
            WHERE status = 'PUBLISHED' AND problem_no > #{problemNo}
            ORDER BY problem_no ASC LIMIT 1
            """)
    ProblemNavRow selectNext(@Param("problemNo") int problemNo);
}
