const RECENT_KEY = "aj:random:recent";
const RECENT_LIMIT = 20;

/** 最近随机抽到的题号，最新的在前；用于让「随机一题」尽量不重复。 */
export function recentRandomProblemNos(): number[] {
  try {
    const raw = sessionStorage.getItem(RECENT_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed)
      ? parsed.filter((item): item is number => typeof item === "number")
      : [];
  } catch {
    return [];
  }
}

export function rememberRandomProblemNo(problemNo: number) {
  const next = [problemNo, ...recentRandomProblemNos().filter((no) => no !== problemNo)].slice(
    0,
    RECENT_LIMIT
  );
  try {
    sessionStorage.setItem(RECENT_KEY, JSON.stringify(next));
  } catch {
    // 隐私模式等存储不可用时忽略，随机功能仍可用
  }
}
