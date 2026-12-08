"""Fictional Brand Kits and complete 6-step showcase projects for Public Demo workspaces."""

from datetime import datetime, timezone
import uuid

from sqlalchemy.orm import Session

from app.models.creator import (
    BrandKit,
    Brief,
    Idea,
    MetricSnapshot,
    PostVariant,
    Project,
    Review,
    Revision,
)
from app.services.creator.rubric import DEFAULT_CHECKLIST_STATE


def seed_demo_workspace(
    db: Session,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
) -> dict[str, int]:
    """Seed 2 fictional Brand Kits and 2 complete 6-step showcase projects."""
    luna_kit = BrandKit(
        user_id=user_id,
        workspace_id=workspace_id,
        shop_name="Luna Botanical — Skincare Studio",
        tagline="Dịu lành từ thiên nhiên • Chăm da khoa học",
        tone="tinh tế, chân thực, am hiểu thành phần",
        brand_voice="Xưng 'Luna', gọi người đọc là 'bạn'. Giải thích cơ chế hoạt chất rõ ràng, không giật tít hay hứa hẹn thần thánh.",
        forbidden_claims="Không cam kết trị khỏi dứt điểm 100%, không dùng từ 'trắng bật tông sau 1 đêm', không so sánh hạ thấp đối thủ.",
        default_cta="Nhắn tin cho Luna để được chuyên viên soi bảng thành phần phù hợp với làn da của bạn.",
        heading_font="Be Vietnam Pro",
        body_font="Lora",
        bg_color="#F8F6F1",
        text_color="#1F2421",
        accent_color="#5E7461",
        visual_style="Minimalist studio botanical photography, soft natural daylight, warm cream stone surface, matte sage accents, 40% negative space.",
        logo_position_note="Góc trên bên phải, kích thước nhỏ tinh tế, độ mờ 85%.",
        is_default=True,
    )
    aura_kit = BrandKit(
        user_id=user_id,
        workspace_id=workspace_id,
        shop_name="Aura Roastery — Specialty Coffee",
        tagline="Rang mộc thủ công • Đậm hương bản địa",
        tone="ấm áp, am hiểu, gần gũi",
        brand_voice="Xưng 'Aura', gọi người đọc là 'bạn'. Chia sẻ hương vị và kỹ thuật pha chế thực tế, dễ áp dụng tại nhà.",
        forbidden_claims="Không khẳng định cà phê chữa bệnh hoặc thay thế bữa ăn; không tự nhận 'ngon nhất Việt Nam'.",
        default_cta="Lưu lại công thức và ghé Aura chọn hạt rang mới mỗi tuần nhé.",
        heading_font="Be Vietnam Pro",
        body_font="Inter",
        bg_color="#FAF7F2",
        text_color="#1C1917",
        accent_color="#B45309",
        visual_style="Warm editorial specialty coffee aesthetic, amber glass carafe, linen texture, crisp morning shadows.",
        logo_position_note="Góc dưới bên trái hoặc watermark mờ chính giữa dưới.",
        is_default=False,
    )
    db.add_all([luna_kit, aura_kit])
    db.flush()

    # Project 1: Complete 6-step showcase (Luna Botanical)
    p1 = Project(
        user_id=user_id,
        workspace_id=workspace_id,
        title="[Mẫu] Serum Rau Má B5 — Phục hồi da nhạy cảm",
        status="published_manual",
        platforms=["facebook", "tiktok"],
        is_demo=True,
        published_manual_at=datetime.now(timezone.utc),
        published_notes="Simulated Demo Showcase — Luna Botanical (Demo Fanpage)",
    )
    db.add(p1)
    db.flush()

    b1 = Brief(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p1.id,
        topic="Serum Rau Má B5 5% phục hồi hàng rào bảo vệ cho da dầu mụn nhạy cảm",
        audience="Nhân viên văn phòng 22–32 tuổi tại đô thị, da dễ kích ứng khi dùng treatment hoặc ngồi điều hòa cả ngày",
        objective="trust",
        platforms=["facebook", "tiktok"],
        format_by_platform={"facebook": "image_post", "tiktok": "short_video"},
        product="Luna Cica B5 Repair Serum 30ml",
        pain_point="Da châm chích, đỏ rát sau khi tẩy tế bào chết hoặc dùng retinol nhưng ngại thoa kem đặc gây bí tắc lỗ chân lông.",
        insight="Người dùng da dầu nhạy cảm muốn kết cấu thấm nhanh, bảng thành phần minh bạch nồng độ hơn là lời quảng cáo chung chung.",
        key_message="Làm dịu da tức thì với 5% Panthenol (B5) kết hợp chiết xuất Rau Má tinh khiết, kết cấu mỏng nhẹ không nhờn rít.",
        tone=luna_kit.tone,
        content_pillar="Giáo dục thành phần & Phục hồi da",
        angle="Giải mã 3 dấu hiệu hàng rào da suy yếu và cách phối hợp B5 đúng nhịp",
        keywords=["serum B5", "phục hồi da nhạy cảm", "rau má cica"],
        facts=[
            "Chứa 5% Panthenol (Vitamin B5) và chiết xuất Centella Asiatica",
            "Không cồn khô, không hương liệu nhân tạo",
            "Dung tích 30ml, kết cấu gel-serum thấm nhanh trong 15 giây",
        ],
        source_urls=["https://example.com/luna-botanical-cica-b5"],
        offer="Tư vấn routine phục hồi 1-1 miễn phí cho khách mới",
        brand_voice=luna_kit.brand_voice,
        forbidden_claims=luna_kit.forbidden_claims,
        cta=luna_kit.default_cta,
        language="vi",
        target_duration_seconds=30,
        research_summary={
            "audienceSummary": "Người trẻ 22–32 tuổi thường xuyên dùng hoạt chất (BHA/Retinol) nhưng thiếu bước làm dịu đúng cách.",
            "painPoints": [
                "Khó phân biệt da thiếu ẩm với da kích ứng hàng rào bảo vệ.",
                "Sợ serum phục hồi quá đặc gây lên mụn ẩn.",
            ],
            "assumedInsights": [
                "[Giả định] Định dạng giải thích ngắn kèm ví dụ trực quan dễ tạo lượt lưu bài (Save) cao hơn bài bán hàng trực diện."
            ],
            "contentOpportunities": [
                "Checklist 3 dấu hiệu cần ngưng treatment để cấp cứu với B5.",
                "Video cận cảnh kết cấu thấm nhanh trong 15 giây.",
            ],
            "isMock": True,
        },
    )
    db.add(b1)

    idea1 = Idea(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p1.id,
        title="3 dấu hiệu hàng rào da đang 'cầu cứu' mà bạn hay bỏ qua",
        hook="Rửa mặt xong thấy da căng rát nhưng vùng chữ T vẫn đổ dầu? Đừng vội tăng thêm tẩy da chết.",
        angle="Giáo dục nhận biết da mất cân bằng ẩm-dầu và vai trò 5% Panthenol",
        content_pillar="Giáo dục thành phần",
        reason="Đánh trúng hiểu lầm phổ biến của nhóm da dầu nhạy cảm.",
        assumptions=["[Giả định] Người xem từng gặp cảm giác vừa khô căng vừa đổ dầu."],
        is_selected=True,
        is_mock=True,
    )
    idea2 = Idea(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p1.id,
        title="Test độ thấm Serum Cica B5 trên da dầu chỉ trong 15 giây",
        hook="Nhiều bạn ngại serum B5 vì sợ dính rít—cùng Luna kiểm chứng kết cấu thực tế sau 15 giây nhé.",
        angle="Chứng minh trải nghiệm kết cấu mỏng nhẹ không bí da",
        content_pillar="Trải nghiệm sản phẩm",
        reason="Giảm rào cản lớn nhất trước khi mua serum phục hồi.",
        assumptions=["[Giả định] Khách hàng ưu tiên độ thoáng da trong khí hậu nóng ẩm."],
        is_selected=False,
        is_mock=True,
    )
    db.add_all([idea1, idea2])
    db.flush()

    full_checklist = {k: True for k in DEFAULT_CHECKLIST_STATE}

    fb_variant = PostVariant(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p1.id,
        idea_id=idea1.id,
        platform="facebook",
        format="image_post",
        status="published_manual",
        hook="Rửa mặt xong thấy da căng rát nhưng vùng chữ T vẫn đổ dầu? Có thể hàng rào da của bạn đang quá tải chứ không phải thiếu sạch đâu.",
        context="Nhiều bạn dùng BHA/Retinol đều đặn nhưng lại bỏ qua bước đệm phục hồi, khiến da càng khô căng bên trong và tiết dầu bù trừ nhiều hơn.",
        body=(
            "Nếu gặp 3 dấu hiệu dưới đây, hãy tạm giảm tần suất hoạt chất mạnh trong 5–7 ngày:\n"
            "• Da châm chích nhẹ ngay cả khi thoa toner dịu nhẹ.\n"
            "• Hai bên cánh mũi hoặc má ửng đỏ khi ngồi điều hòa lâu.\n"
            "• Bề mặt đổ dầu nhanh nhưng nền da sần và kém mịn.\n\n"
            "Lúc này, Luna ưu tiên công thức tối giản với 5% Panthenol (Vitamin B5) kết hợp chiết xuất Rau Má (Cica) giúp làm dịu cảm giác khó chịu và hỗ trợ giữ ẩm ổn định. Kết cấu gel-serum không cồn khô, không hương liệu, thấm gọn trong khoảng 15 giây nên da dầu mụn vẫn dùng thoải mái sáng và tối."
        ),
        cta=luna_kit.default_cta,
        hashtags=["#LunaBotanical", "#SerumB5", "#PhucHoiDa", "#ChamDaKhoaHoc"],
        keywords=["serum B5", "phục hồi da nhạy cảm"],
        cover_text="3 DẤU HIỆU DA CẦN PHỤC HỒI VỚI B5",
        image_plan={
            "image_type": "single",
            "slide_count": 1,
            "headline": "Da dầu vẫn cần phục hồi dịu nhẹ",
            "supportingText": "• 5% Panthenol (B5) làm dịu vùng da căng rát\n• Chiết xuất Rau Má tinh khiết, không cồn khô\n• Kết cấu gel-serum thấm nhanh trong 15 giây",
            "cta": "Tìm hiểu routine dịu nhẹ",
            "keyVisual": "Chai serum thủy tinh mờ tông xanh lá nhạt đặt trên phiến đá kem ấm cùng giọt serum trong suốt và lá rau má tươi.",
            "layout": "Tỷ lệ 4:5 tối giản với 40% khoảng thở bên trái để đặt tiêu đề và 3 gạch đầu dòng rõ nét.",
            "colors": {"bg": "#F8F6F1", "text": "#1F2421", "accent": "#5E7461"},
            "typography": "Be Vietnam Pro Bold cho tiêu đề, Lora Regular cho chú thích ngắn.",
            "altText": "Chai Serum Rau Má B5 5% của Luna Botanical trên nền đá kem tối giản.",
            "imagePrompts": [
                "Minimalist skincare studio photography, frosted glass dropper bottle of Cica B5 serum on warm cream travertine stone, fresh centella leaf, soft morning daylight, 40% negative space on left, sage green accent palette #F8F6F1 #5E7461, editorial clean shot."
            ],
        },
        assumptions=["[Giả định] Người đọc đang tìm giải pháp làm dịu song song với routine treatment."],
        warnings=[],
        is_mock=True,
        checklist_state=full_checklist,
    )

    tt_variant = PostVariant(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p1.id,
        idea_id=idea1.id,
        platform="tiktok",
        format="short_video",
        status="ready",
        hook="Da vừa đổ dầu vừa châm chích khi thoa đồ dưỡng? Khoan tẩy da chết thêm nhé!",
        context="Video 30 giây chỉ ra sai lầm chăm da dầu nhạy cảm và cách kiểm tra kết cấu Serum B5.",
        body=(
            "[0-4s] Quay cận cảnh trạng thái da bóng dầu nhưng đỏ nhẹ hai bên má, chèn chữ: 'Da dầu vẫn có thể đang thiếu phục hồi'.\n"
            "[4-16s] Chỉ nhanh 3 dấu hiệu quá tải hàng rào da và giải thích vai trò 5% Panthenol + Rau Má.\n"
            "[16-25s] Thoa 2 giọt gel-serum lên mu bàn tay, đếm 15 giây chứng minh bề mặt ráo mịn không dính.\n"
            "[25-30s] Nhắc người xem lưu video và nhắn cho Luna để kiểm tra routine hiện tại."
        ),
        cta="Lưu lại video để rà lại routine tối nay hoặc nhắn Luna soi bảng thành phần nhé.",
        hashtags=["#LunaBotanical", "#ChamDaNhayCam", "#SerumRauMaB5", "#SkincareRoutine"],
        keywords=["da dầu nhạy cảm", "serum B5"],
        cover_text="Đừng vội tẩy da chết khi da đang căng rát",
        video_plan={
            "title": "3 dấu hiệu da dầu cần phục hồi B5 (30s)",
            "duration": 30,
            "scenes": [
                {
                    "start": 0,
                    "end": 4,
                    "purpose": "Hook giữ chân",
                    "narration": "Rửa mặt xong da căng rát nhưng vẫn đổ dầu? Khoan tẩy da chết thêm nhé!",
                    "visual": "Cận cảnh mặt trước gương ánh sáng tự nhiên, biểu cảm băn khoăn.",
                    "overlay": "Da dầu vẫn có thể đang 'quá tải'?",
                    "audio": "Nhịp lo-fi nhẹ nhàng, âm lượng vừa phải.",
                },
                {
                    "start": 4,
                    "end": 16,
                    "purpose": "Giải thích vấn đề",
                    "narration": "Đó thường là dấu hiệu hàng rào ẩm suy yếu. Hãy tạm ngưng hoạt chất mạnh và ưu tiên 5% Panthenol B5 cùng chiết xuất Rau Má.",
                    "visual": "Cầm chai Luna Cica B5 Serum ngang tầm mắt, chèn 3 bullet ngắn.",
                    "overlay": "5% Panthenol B5 + Cica • Không cồn khô",
                    "audio": "Giọng đọc rõ ràng, tốc độ vừa.",
                },
                {
                    "start": 16,
                    "end": 25,
                    "purpose": "Chứng minh kết cấu",
                    "narration": "Kết cấu gel-serum không hương liệu, thấm gọn chỉ sau khoảng 15 giây nên da dầu vẫn rất thoáng.",
                    "visual": "Nhỏ giọt serum lên mu bàn tay, tán đều và chạm giấy thấm dầu không dính.",
                    "overlay": "Thấm nhanh ~15s • Không nhờn rít",
                    "audio": "Âm thanh giọt serum nhẹ + nhạc nền.",
                },
                {
                    "start": 25,
                    "end": 30,
                    "purpose": "CTA tự nhiên",
                    "narration": "Lưu lại video này hoặc nhắn tin cho Luna để tụi mình gợi ý routine dịu nhẹ cho bạn.",
                    "visual": "Sản phẩm đặt cạnh lá rau má trên bàn sáng, giữ vùng an toàn chữ.",
                    "overlay": "Nhắn Luna để được tư vấn routine",
                    "audio": "Nhạc kết êm.",
                },
            ],
        },
        assumptions=[],
        warnings=[],
        is_mock=True,
        checklist_state=full_checklist,
    )
    db.add_all([fb_variant, tt_variant])
    db.flush()

    db.add_all(
        [
            Revision(
                user_id=user_id,
                workspace_id=workspace_id,
                variant_id=fb_variant.id,
                version_number=1,
                source="ai_generate",
                note="Bản nháp khởi tạo từ công thức PAS",
                snapshot_json={
                    "hook": fb_variant.hook,
                    "context": fb_variant.context,
                    "body": fb_variant.body,
                    "cta": fb_variant.cta,
                    "hashtags": fb_variant.hashtags,
                    "keywords": fb_variant.keywords,
                    "cover_text": fb_variant.cover_text,
                    "image_plan": fb_variant.image_plan,
                    "video_plan": None,
                },
            ),
            Revision(
                user_id=user_id,
                workspace_id=workspace_id,
                variant_id=tt_variant.id,
                version_number=1,
                source="ai_generate",
                note="Bản nháp khởi tạo kịch bản TikTok 30s",
                snapshot_json={
                    "hook": tt_variant.hook,
                    "context": tt_variant.context,
                    "body": tt_variant.body,
                    "cta": tt_variant.cta,
                    "hashtags": tt_variant.hashtags,
                    "keywords": tt_variant.keywords,
                    "cover_text": tt_variant.cover_text,
                    "image_plan": None,
                    "video_plan": tt_variant.video_plan,
                },
            ),
            Review(
                user_id=user_id,
                workspace_id=workspace_id,
                variant_id=fb_variant.id,
                total_score=93,
                criteria_scores=[
                    {"key": "audience_objective", "label": "Phù hợp đối tượng & mục tiêu", "score": 19, "max_score": 20, "feedback": "Đúng tệp da dầu nhạy cảm cần thông tin minh bạch."},
                    {"key": "hook_honesty", "label": "Hook thu hút nhưng trung thực", "score": 19, "max_score": 20, "feedback": "Câu hỏi mở sát thực tế, không phóng đại."},
                    {"key": "value_clarity", "label": "Nội dung rõ ràng & giá trị cụ thể", "score": 18, "max_score": 20, "feedback": "Có 3 dấu hiệu cụ thể và nồng độ 5% rõ ràng."},
                    {"key": "platform_format", "label": "Chuẩn định dạng Facebook/TikTok", "score": 14, "max_score": 15, "feedback": "Ngắt đoạn thoáng, dễ đọc trên di động."},
                    {"key": "cta", "label": "CTA tự nhiên & rõ hành động", "score": 9, "max_score": 10, "feedback": "CTA đúng giọng văn Brand Kit Luna."},
                    {"key": "keywords_hashtags", "label": "Từ khóa & ngữ cảnh", "score": 5, "max_score": 5, "feedback": "Hashtag gọn, đúng chủ đề."},
                    {"key": "readability_media", "label": "Độ dễ đọc & kế hoạch Media", "score": 9, "max_score": 10, "feedback": "Có Image Plan và prompt bám bảng màu thương hiệu."},
                ],
                warnings=[],
                is_mock=True,
            ),
            MetricSnapshot(
                user_id=user_id,
                workspace_id=workspace_id,
                variant_id=tt_variant.id,
                platform="tiktok",
                views=2450,
                likes=186,
                comments=24,
                shares=19,
                saves=64,
                completed_views=780,
                average_watch_seconds=21.4,
                duration_seconds=30.0,
                notes="Snapshot mẫu minh họa phân tách average_watch_pct và completion_rate_pct (Facebook reach để trống có chủ đích).",
            ),
        ]
    )

    # Project 2: Second complete showcase (Aura Roastery)
    p2 = Project(
        user_id=user_id,
        workspace_id=workspace_id,
        title="[Mẫu] Cold Brew ủ lạnh 18 giờ — Hương cam chanh thanh mát",
        status="draft",
        platforms=["facebook", "tiktok"],
        is_demo=True,
    )
    db.add(p2)
    db.flush()

    b2 = Brief(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p2.id,
        topic="Cách pha Cold Brew hạt Arabica Cầu Đất ủ lạnh 18 giờ tại nhà không bị đắng gắt",
        audience="Người làm việc sáng tạo thích cà phê specialty nhẹ nhàng, ít chua gắt",
        objective="education",
        platforms=["facebook", "tiktok"],
        format_by_platform={"facebook": "carousel", "tiktok": "short_video"},
        product="Hạt Arabica Cầu Đất Rang Mộc Aura 250g",
        pain_point="Tự ngâm cà phê tại nhà thường bị quá đắng hoặc nhạt hương vì sai tỷ lệ nước và cỡ xay.",
        insight="Chỉ cần đúng 3 thông số (tỷ lệ 1:10, xay thô, ủ ngăn mát 18h) là ai cũng pha được.",
        key_message="Hương vị thanh ngọt hậu vị cam chanh nhờ quy trình ủ lạnh chuẩn tỷ lệ.",
        tone=aura_kit.tone,
        keywords=["cold brew", "arabica cầu đất", "pha cà phê tại nhà"],
        facts=["Tỷ lệ khuyến nghị 1:10 (50g cà phê : 500ml nước lọc)", "Thời gian ủ ngăn mát 16–18 giờ"],
        brand_voice=aura_kit.brand_voice,
        forbidden_claims=aura_kit.forbidden_claims,
        cta=aura_kit.default_cta,
        language="vi",
        target_duration_seconds=25,
    )
    db.add(b2)

    idea_p2 = Idea(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p2.id,
        title="Công thức Cold Brew 1:10 không cân cầu kỳ cho sáng bận rộn",
        hook="Ủ một bình tối hôm trước, sáng hôm sau có ngay ly Cold Brew mát thanh không gắt cổ.",
        angle="Hướng dẫn từng bước bằng dụng cụ sẵn có trong bếp",
        content_pillar="Hướng dẫn pha chế",
        reason="Thực tế, dễ lưu lại áp dụng ngay cuối tuần.",
        assumptions=[],
        is_selected=True,
        is_mock=True,
    )
    db.add(idea_p2)
    db.flush()

    p2_fb = PostVariant(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=p2.id,
        idea_id=idea_p2.id,
        platform="facebook",
        format="carousel",
        status="draft",
        hook="Ủ một bình từ tối nay, sáng mai bạn có sẵn 5 ngày cà phê thanh mát trong tủ lạnh mà không cần máy pha.",
        context="Công thức tối giản từ Aura Roastery dành cho hạt Arabica Cầu Đất rang vừa.",
        body=(
            "Chỉ cần nhớ bộ 3 thông số đơn giản:\n"
            "1. Cỡ xay thô (tương đương muối biển hạt to).\n"
            "2. Tỷ lệ 1:10 (50g cà phê + 500ml nước lọc nhiệt độ phòng).\n"
            "3. Ủ kín trong ngăn mát 16–18 giờ rồi lọc qua giấy hoặc rây mịn.\n\n"
            "Thành phẩm giữ được vị ngọt dịu tự nhiên, uống cùng đá viên hoặc thêm lát cam tươi cực kỳ sảng khoái."
        ),
        cta=aura_kit.default_cta,
        hashtags=["#AuraRoastery", "#ColdBrewTaiNha", "#ArabicaCauDat"],
        keywords=["cold brew", "pha cà phê"],
        cover_text="CÔNG THỨC COLD BREW 1:10 CHUẨN VỊ",
        image_plan={
            "image_type": "carousel",
            "slide_count": 4,
            "headline": "Cold Brew 18 giờ không đắng gắt",
            "supportingText": "• Tỷ lệ 1:10 dễ nhớ (50g : 500ml)\n• Xay thô như muối biển\n• Ủ ngăn mát 16–18 tiếng",
            "cta": "Lưu lại công thức cuối tuần",
            "keyVisual": "Bình thủy tinh hổ phách đựng Cold Brew trong vắt đặt trên khăn linen mộc cùng vài hạt Arabica.",
            "layout": "Carousel 4 slide: Slide 1 bìa tiêu đề lớn, Slide 2-3 thông số, Slide 4 thành phẩm cùng lát cam.",
            "colors": {"bg": "#FAF7F2", "text": "#1C1917", "accent": "#B45309"},
            "typography": "Be Vietnam Pro SemiBold + JetBrains Mono cho thông số 1:10 / 18h.",
            "altText": "Bình Cold Brew ủ lạnh cùng túi hạt Aura Roastery.",
            "imagePrompts": [
                "Editorial specialty coffee photography, amber glass carafe of cold brew coffee on warm linen table, roasted arabica beans, natural morning shadows, warm cream and amber palette #FAF7F2 #B45309."
            ],
        },
        assumptions=[],
        warnings=[],
        is_mock=True,
        checklist_state=dict(DEFAULT_CHECKLIST_STATE),
    )
    db.add(p2_fb)
    db.flush()

    db.add(
        Revision(
            user_id=user_id,
            workspace_id=workspace_id,
            variant_id=p2_fb.id,
            version_number=1,
            source="ai_generate",
            note="Bản nháp Carousel khởi tạo",
            snapshot_json={
                "hook": p2_fb.hook,
                "context": p2_fb.context,
                "body": p2_fb.body,
                "cta": p2_fb.cta,
                "hashtags": p2_fb.hashtags,
                "keywords": p2_fb.keywords,
                "cover_text": p2_fb.cover_text,
                "image_plan": p2_fb.image_plan,
                "video_plan": None,
            },
        )
    )
    db.commit()
    return {"brand_kits_seeded": 2, "projects_seeded": 2}


def create_demo_project_sample(
    db: Session,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
) -> Project:
    """Create a complete 6-step `[Demo] Cloud Computing là gì?` sample project on demand."""
    project = Project(
        user_id=user_id,
        workspace_id=workspace_id,
        title="[Demo] Cloud Computing là gì?",
        status="draft",
        platforms=["facebook", "tiktok"],
        is_demo=True,
    )
    db.add(project)
    db.flush()

    brief = Brief(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=project.id,
        topic="Giải thích Cloud Computing (Điện toán đám mây) cho người mới bắt đầu theo cách dễ hiểu",
        audience="Sinh viên công nghệ & chủ shop nhỏ muốn hiểu vì sao phần mềm chạy trên cloud",
        objective="education",
        platforms=["facebook", "tiktok"],
        format_by_platform={"facebook": "image_post", "tiktok": "short_video"},
        pain_point="Thuật ngữ kỹ thuật IaaS, PaaS, SaaS quá trừu tượng khiến người mới khó hình dung.",
        insight="Ví von thuê điện lưới hoặc căn hộ dịch vụ giúp người nghe hiểu ngay trong 15 giây.",
        key_message="Cloud Computing giống như dùng điện lưới: dùng bao nhiêu trả bấy nhiêu, không cần tự mua máy phát điện.",
        tone="rõ ràng, gần gũi, dễ hình dung",
        keywords=["cloud computing", "điện toán đám mây", "người mới"],
        facts=[
            "3 mô hình phổ biến: SaaS, PaaS, IaaS",
            "Truy cập tài nguyên tính toán qua Internet thay vì mua máy chủ vật lý cố định",
        ],
        language="vi",
        target_duration_seconds=25,
    )
    db.add(brief)

    idea = Idea(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=project.id,
        title="Ví von Cloud Computing như dùng điện lưới quốc gia",
        hook="Thay vì tự mua máy phát điện đặt ở phòng khách, bạn chỉ cần cắm phích và trả tiền theo số điện dùng.",
        angle="Ẩn dụ đời sống cho người không chuyên IT",
        content_pillar="Kiến thức nền tảng",
        reason="Loại bỏ rào cản thuật ngữ khô khan.",
        assumptions=[],
        is_selected=True,
        is_mock=True,
    )
    db.add(idea)
    db.flush()

    fb_v = PostVariant(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=project.id,
        idea_id=idea.id,
        platform="facebook",
        format="image_post",
        status="draft",
        hook="Hiểu nhanh Cloud Computing trong 30 giây: Hãy nghĩ đến cách chúng ta dùng điện lưới hằng ngày.",
        context="Nhiều người nghe 'lên mây' là thấy phức tạp, nhưng thực chất ý tưởng lại rất quen thuộc.",
        body=(
            "Ngày xưa muốn có điện, bạn phải tự mua máy phát, tự đổ xăng và tự sửa khi hỏng.\n"
            "Với điện lưới, bạn chỉ cần cắm phích: cần nhiều bật nhiều, không dùng thì tắt, cuối tháng trả đúng phần đã xài.\n\n"
            "Cloud Computing cũng vậy: thay vì tự mua tủ server tốn kém, bạn thuê sức mạnh tính toán và lưu trữ qua Internet:\n"
            "• IaaS: Thuê hạ tầng thô (như thuê đất & điện nước).\n"
            "• PaaS: Thuê nền tảng dựng app sẵn.\n"
            "• SaaS: Dùng phần mềm hoàn chỉnh ngay trên trình duyệt."
        ),
        cta="Lưu bài viết này lại nếu bạn đang bắt đầu tìm hiểu về hạ tầng Cloud nhé!",
        hashtags=["#CloudComputing", "#KienThucCongNghe", "#AutoContentDemo"],
        keywords=["cloud computing", "IaaS", "PaaS", "SaaS"],
        cover_text="CLOUD COMPUTING DỄ HIỂU NHƯ DÙNG ĐIỆN LƯỚI",
        image_plan={
            "image_type": "infographic",
            "slide_count": 1,
            "headline": "Cloud Computing = Dùng điện lưới",
            "supportingText": "• Không cần tự mua & bảo trì server\n• Co giãn linh hoạt theo lưu lượng\n• 3 lớp quen thuộc: IaaS · PaaS · SaaS",
            "cta": "Lưu để ôn nhanh",
            "keyVisual": "Minh họa tối giản so sánh 1 bên tủ server cồng kềnh và 1 bên biểu tượng đám mây kết nối laptop nhẹ nhàng.",
            "layout": "Infographic chia 2 cột tương phản sáng sủa, 35% khoảng trắng.",
            "colors": {"bg": "#FAFAFA", "text": "#09090B", "accent": "#2563EB"},
            "typography": "Be Vietnam Pro + JetBrains Mono cho nhãn IaaS / PaaS / SaaS.",
            "altText": "Sơ đồ so sánh máy chủ truyền thống và Cloud Computing.",
            "imagePrompts": [
                "Clean SaaS editorial vector infographic style on off-white #FAFAFA background, cobalt blue #2563EB accents, comparing physical server rack vs lightweight cloud computing grid, crisp modern typography, generous whitespace."
            ],
        },
        assumptions=[],
        warnings=[],
        is_mock=True,
        checklist_state=dict(DEFAULT_CHECKLIST_STATE),
    )

    tt_v = PostVariant(
        user_id=user_id,
        workspace_id=workspace_id,
        project_id=project.id,
        idea_id=idea.id,
        platform="tiktok",
        format="short_video",
        status="draft",
        hook="Ai hỏi Cloud Computing là gì, bạn chỉ cần trả lời bằng ví dụ ổ cắm điện!",
        context="Video giải thích nhanh 25s cho người mới.",
        body=(
            "[0-5s] Đưa ổ cắm điện ra trước camera: Cloud giống hệt điện lưới.\n"
            "[5-18s] So sánh tự mua server vs thuê tài nguyên qua Internet, chèn 3 thẻ IaaS / PaaS / SaaS.\n"
            "[18-25s] Tóm lại: Dùng bao nhiêu trả bấy nhiêu, scale nhanh khi có nhiều người dùng."
        ),
        cta="Follow để xem thêm chuỗi giải thích công nghệ 30 giây nhé!",
        hashtags=["#CloudComputing", "#Tech30s", "#SinhVienIT"],
        keywords=["cloud computing", "điện toán đám mây"],
        cover_text="Cloud Computing là gì trong 25 giây?",
        video_plan={
            "title": "Giải thích Cloud Computing trong 25s",
            "duration": 25,
            "scenes": [
                {
                    "start": 0,
                    "end": 5,
                    "purpose": "Hook trực quan",
                    "narration": "Ai hỏi Cloud Computing là gì, cứ ví von nó như ổ cắm điện này!",
                    "visual": "Cầm phích cắm điện trước màn hình laptop.",
                    "overlay": "Cloud Computing = Điện lưới?",
                    "audio": "Nhịp beat công nghệ nhẹ.",
                },
                {
                    "start": 5,
                    "end": 18,
                    "purpose": "Giải thích cốt lõi",
                    "narration": "Thay vì tự mua server đắt đỏ, bạn thuê máy chủ qua Internet với 3 lớp: IaaS, PaaS và SaaS.",
                    "visual": "Chèn 3 thẻ chữ gọn bên trái khung hình (tránh vùng icon bên phải).",
                    "overlay": "IaaS (Hạ tầng) · PaaS (Nền tảng) · SaaS (Phần mềm)",
                    "audio": "Giọng đọc dứt khoát.",
                },
                {
                    "start": 18,
                    "end": 25,
                    "purpose": "Kết & CTA",
                    "narration": "Dùng bao nhiêu trả bấy nhiêu, rất phù hợp cho startup và shop nhỏ.",
                    "visual": "Tổng kết 2 dòng trên nền tối tối giản.",
                    "overlay": "Lưu video nếu thấy dễ hiểu!",
                    "audio": "Nhạc kết.",
                },
            ],
        },
        assumptions=[],
        warnings=[],
        is_mock=True,
        checklist_state=dict(DEFAULT_CHECKLIST_STATE),
    )
    db.add_all([fb_v, tt_v])
    db.flush()

    db.add_all(
        [
            Revision(
                user_id=user_id,
                workspace_id=workspace_id,
                variant_id=fb_v.id,
                version_number=1,
                source="ai_generate",
                note="Khởi tạo mẫu [Demo] Cloud Computing",
                snapshot_json={
                    "hook": fb_v.hook,
                    "context": fb_v.context,
                    "body": fb_v.body,
                    "cta": fb_v.cta,
                    "hashtags": fb_v.hashtags,
                    "keywords": fb_v.keywords,
                    "cover_text": fb_v.cover_text,
                    "image_plan": fb_v.image_plan,
                    "video_plan": None,
                },
            ),
            Revision(
                user_id=user_id,
                workspace_id=workspace_id,
                variant_id=tt_v.id,
                version_number=1,
                source="ai_generate",
                note="Khởi tạo kịch bản TikTok mẫu",
                snapshot_json={
                    "hook": tt_v.hook,
                    "context": tt_v.context,
                    "body": tt_v.body,
                    "cta": tt_v.cta,
                    "hashtags": tt_v.hashtags,
                    "keywords": tt_v.keywords,
                    "cover_text": tt_v.cover_text,
                    "image_plan": None,
                    "video_plan": tt_v.video_plan,
                },
            ),
        ]
    )
    db.commit()
    db.refresh(project)
    return project
