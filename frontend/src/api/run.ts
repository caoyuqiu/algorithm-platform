import { request } from "./http";

export interface RunResult {
  status: string;
  stdout: string;
  stderr: string;
  timeMs: number | null;
  memoryKb: number | null;
  message: string;
}

export interface RunCodePayload {
  problemNo: number;
  language: string;
  sourceCode: string;
  input: string;
}

/** 运行自测：用自定义输入跑一次，不产生提交记录。 */
export function runCode(payload: RunCodePayload): Promise<RunResult> {
  return request<RunResult>("/run", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}
