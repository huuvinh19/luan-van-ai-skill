# Luận Văn AI Skill

Hướng dẫn AI hỗ trợ bài học thuật: bám đề, không bịa số liệu/nguồn, viết tự nhiên và chấm theo rubric. Có thể mở trực tiếp [SKILL.md](SKILL.md) trên GitHub, không cần giải nén.

- **Assignment Mode:** 4 bước bám brief và tiêu chí Pass/Merit/Distinction; phù hợp bài BTEC và assignment đại học.
- **Thesis Mode:** chọn công đoạn phù hợp từ 14 module nghiên cứu; không buộc làm đủ tất cả cho một bài nhỏ.

**Trong chat:** gửi link tới `SKILL.md` và nói “Dùng Assignment Mode, đây là đề và rubric…”. Đổi thành Thesis Mode khi làm nghiên cứu đầy đủ.

**Trên máy:** clone repo rồi chạy `python thesis-workbench/scripts/build_prompt.py --task draft --profile thesis-workbench/templates/project.json --out draft-prompt.md`. Điền dữ kiện thật trước khi dùng; script chỉ ghép prompt. Xem [module](thesis-workbench/prompts/README.md) và [công cụ](thesis-workbench/docs/TOOLS.md).
