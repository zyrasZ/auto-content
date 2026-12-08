import { BrandKit, ImagePlan, VideoPlan } from "./creator-types";

export function buildArtDirectionPrompt(params: {
  brandKit: BrandKit | null;
  imagePlan: ImagePlan | null;
  videoPlan: VideoPlan | null;
  topic: string;
  includeTextOverlay: boolean;
}): string {
  const { brandKit, imagePlan, videoPlan, topic, includeTextOverlay } = params;
  const shop = brandKit?.shop_name || "Thương hiệu";
  const bg = imagePlan?.colors?.bg || brandKit?.bg_color || "#FAFAFA";
  const text = imagePlan?.colors?.text || brandKit?.text_color || "#09090B";
  const accent = imagePlan?.colors?.accent || brandKit?.accent_color || "#2563EB";
  const style = brandKit?.visual_style || "Tối giản hiện đại, ánh sáng tự nhiên sắc nét";
  const fonts = `${brandKit?.heading_font || "Be Vietnam Pro"} + ${brandKit?.body_font || "Inter"}`;

  if (videoPlan) {
    const scene1 = videoPlan.scenes?.[0];
    return [
      `[Prompt ảnh bìa 9:16 cho ${shop}]`,
      `Chủ đề: ${topic}`,
      `Bối cảnh khung hình chính: ${scene1?.visual || imagePlan?.keyVisual || topic}`,
      `Phong cách: ${style}`,
      `Bảng màu thương hiệu: Nền ${bg} · Chữ ${text} · Nhấn ${accent}`,
      includeTextOverlay
        ? `Chèn chữ trên ảnh bìa: "${scene1?.overlay || videoPlan.title}" bằng font ${fonts}, nằm gọn vùng an toàn giữa khung hình.`
        : "Ảnh nền sạch không chữ (chừa 40% khoảng thở để tự chèn chữ sau).",
    ].join("\n");
  }

  return [
    `[Art Direction Prompt cho ${shop}]`,
    `Chủ đề: ${topic}`,
    `Key Visual: ${imagePlan?.keyVisual || topic}`,
    `Bố cục: ${imagePlan?.layout || "Tỷ lệ 4:5 giữ 35–45% khoảng thở"}`,
    `Phong cách & Ánh sáng: ${style}`,
    `Bảng màu 60/30/10: Nền ${bg} · Chữ ${text} · Nhấn ${accent} · Font ${fonts}`,
    includeTextOverlay
      ? `Chữ giới thiệu SP trên ảnh:\n- Headline: "${imagePlan?.headline || topic}"\n- Chi tiết:\n${imagePlan?.supportingText || "• Nêu bật giá trị cốt lõi"}\n- CTA Badge: "${imagePlan?.cta || ""}"`
      : "Ảnh nền sạch không chữ (giữ khoảng trống phía trên/trái để tự chèn chữ sau trong Media Studio).",
    imagePlan?.imagePrompts?.[0] ? `\n[English Studio Prompt]: ${imagePlan.imagePrompts[0]}` : "",
  ]
    .filter(Boolean)
    .join("\n");
}
