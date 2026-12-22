from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta, date

# ==========================================
# 1. วิชา
# ==========================================
class Subject(models.Model):
    name = models.CharField(max_length=100, verbose_name="ชื่อวิชา")

    class Meta:
        verbose_name = "วิชา"
        verbose_name_plural = "วิชา"

    def __str__(self):
        return self.name


# ==========================================
# 2. ชุดบัตรคำ
# ==========================================
class Deck(models.Model):
    name = models.CharField(max_length=200, verbose_name="ชื่อชุดบัตรคำ")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name="วิชา")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="ผู้สร้าง")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="วันที่สร้าง")

    class Meta:
        verbose_name = "ชุดบัตรคำ"
        verbose_name_plural = "ชุดบัตรคำ"

    def __str__(self):
        return self.name


# ==========================================
# 3. บัตรคำ แบบ 4 ตัวเลือก — เก็บตามของเดิมได้เลย
# ==========================================
class Card(models.Model):
    deck = models.ForeignKey(Deck, on_delete=models.CASCADE, verbose_name="ชุดบัตรคำ")
    question = models.TextField(verbose_name="คำถาม")
    option_a = models.CharField(max_length=250, verbose_name="ตัวเลือก ก")
    option_b = models.CharField(max_length=250, verbose_name="ตัวเลือก ข")
    option_c = models.CharField(max_length=250, verbose_name="ตัวเลือก ค")
    option_d = models.CharField(max_length=250, verbose_name="ตัวเลือก ง")
    correct_answer = models.CharField(
        max_length=1,
        choices=[('A', 'ก'), ('B', 'ข'), ('C', 'ค'), ('D', 'ง')],
        verbose_name="คำตอบที่ถูกต้อง"
    )

    class Meta:
        verbose_name = "การ์ด"
        verbose_name_plural = "การ์ด"

    def __str__(self):
        return self.question[:50]

    # ช่วยแปลงรหัสตัวเลือกเป็นข้อความเต็ม
    def get_correct_answer_text(self):
        opt_map = {
            'A': f'ก. {self.option_a}',
            'B': f'ข. {self.option_b}',
            'C': f'ค. {self.option_c}',
            'D': f'ง. {self.option_d}',
        }
        return opt_map.get(self.correct_answer, '-')


# ==========================================
# 4. ประวัติการทบทวน + อัลกอริทึม SM-2  ✅ เพิ่มส่วนนี้ต่อท้าย
# ==========================================
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="ผู้ใช้")
    card = models.ForeignKey(Card, on_delete=models.CASCADE, verbose_name="บัตรคำ")
    
    # === ฟิลด์สำหรับอัลกอริทึม SM-2 ===
    efactor = models.FloatField(default=2.5, verbose_name="ค่าความคุ้นเคย")
    interval = models.IntegerField(default=1, verbose_name="ช่วงเวลาทบทวน (วัน)")
    repetitions = models.IntegerField(default=0, verbose_name="จำนวนครั้งที่ตอบถูกต่อเนื่อง")
    next_review_date = models.DateField(default=date.today, verbose_name="วันที่ต้องทบทวนครั้งต่อไป")
    last_review_date = models.DateField(null=True, blank=True, verbose_name="วันที่ทบทวนล่าสุด")
    
    class Meta:
        unique_together = ('user', 'card')
        verbose_name = "ประวัติการทบทวน"
        verbose_name_plural = "ประวัติการทบทวน"

    def __str__(self):
        return f"{self.user.username} - {self.card.question[:20]}"

    # === ฟังก์ชันหลักของอัลกอริทึม SM-2 ===
    def process_review(self, quality):
        """
        quality = คะแนนที่ผู้ใช้ให้ (0-5)
        0 = จำไม่ได้เลย, 5 = ตอบได้อย่างถูกต้องและรวดเร็วสมบูรณ์
        """
        if quality >= 3:
            # ตอบถูก
            if self.repetitions == 0:
                self.interval = 1
            elif self.repetitions == 1:
                self.interval = 6
            else:
                self.interval = round(self.interval * self.efactor)
            
            self.repetitions += 1
            
            # ปรับค่า EF
            self.efactor = self.efactor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
            if self.efactor < 1.3:
                self.efactor = 1.3
        else:
            # ตอบผิด
            self.repetitions = 0
            self.interval = 1
            self.efactor = max(1.3, self.efactor - 0.2)
        
        # ตั้งวันทบทวนถัดไป
        self.last_review_date = date.today()
        self.next_review_date = date.today() + timedelta(days=self.interval)
        self.save()

    def is_due(self):
        """ตรวจสอบว่าถึงเวลาต้องทบทวนหรือยัง"""
        return self.next_review_date <= date.today()
