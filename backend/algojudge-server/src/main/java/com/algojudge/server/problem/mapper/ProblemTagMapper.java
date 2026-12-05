package com.algojudge.server.problem.mapper;

import com.algojudge.server.problem.entity.ProblemTagRow;
import org.apache.ibatis.annotations.Delete;
import org.apache.ibatis.annotations.Insert;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;

@Mapper
public interface ProblemTagMapper {

    @Select("<script>" +
            "SELECT problem_id, tag_id FROM problem_tags WHERE problem_id IN " +
            "<foreach collection='ids' item='id' open='(' separator=',' close=')'>#{id}</foreach>" +
            "</script>")
    List<ProblemTagRow> selectByProblemIds(@Param("ids") List<Long> ids);

    @Select("SELECT problem_id FROM problem_tags WHERE tag_id = #{tagId}")
    List<Long> selectProblemIdsByTagId(@Param("tagId") Long tagId);

    @Delete("DELETE FROM problem_tags WHERE problem_id = #{problemId}")
    int deleteByProblemId(@Param("problemId") Long problemId);

    @Insert("INSERT IGNORE INTO problem_tags(problem_id, tag_id) VALUES(#{problemId}, #{tagId})")
    int insertIgnore(@Param("problemId") Long problemId, @Param("tagId") Long tagId);
}
