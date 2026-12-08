import { VideoPlan } from "./creator-types";

const EPS = 1e-6;

export function validateClientTimeline(plan: VideoPlan | null): string | null {
  if (!plan) return null;
  if (!Number.isFinite(plan.duration) || plan.duration <= 0) {
    return "Thời lượng video phải lớn hơn 0 giây.";
  }
  if (!plan.scenes || plan.scenes.length === 0) {
    return "Kịch bản cần ít nhất 1 phân cảnh.";
  }

  let prevEnd = 0;
  for (let i = 0; i < plan.scenes.length; i++) {
    const s = plan.scenes[i];
    if (i === 0 && Math.abs(s.start - 0) > EPS) {
      return "Phân cảnh #1 phải bắt đầu ở 0 giây.";
    }
    if (s.end <= s.start) {
      return `Phân cảnh #${i + 1}: thời gian kết thúc (${s.end}s) phải lớn hơn bắt đầu (${s.start}s).`;
    }
    if (i > 0 && Math.abs(s.start - prevEnd) > EPS) {
      return `Phân cảnh #${i + 1}: bị hở hoặc chồng lấn (${s.start}s != ${prevEnd}s).`;
    }
    prevEnd = s.end;
  }

  if (Math.abs(prevEnd - plan.duration) > EPS) {
    return `Tổng thời lượng các phân cảnh (${prevEnd}s) chưa khớp thời lượng video (${plan.duration}s).`;
  }
  return null;
}
