package com.algojudge.server.community.dto;

public record PostVoteResponse(int likeCount, int dislikeCount, int myVote) {
}
