from django.db import models


class Pengguna(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('pengajar', 'Pengajar'),
        ('peserta', 'Peserta'),
    ]

    id_pengguna = models.AutoField(primary_key=True)
    nama = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='peserta')
    tanggal_daftar = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'pengguna'

    def __str__(self):
        return f'{self.nama} ({self.role})'


class MataKuliah(models.Model):
    id_mk = models.AutoField(primary_key=True)
    kode_mk = models.CharField(max_length=20, unique=True)
    nama_mk = models.CharField(max_length=150)
    sks = models.PositiveSmallIntegerField(default=2)
    deskripsi = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'mata_kuliah'

    def __str__(self):
        return self.nama_mk


class Kelas(models.Model):
    id_kelas = models.AutoField(primary_key=True)
    mata_kuliah = models.ForeignKey(
        MataKuliah, on_delete=models.CASCADE, related_name='daftar_kelas'
    )
    pengajar = models.ForeignKey(
        Pengguna, on_delete=models.CASCADE, related_name='kelas_diajar'
    )
    nama_kelas = models.CharField(max_length=100)
    tahun_ajaran = models.CharField(max_length=20)

    class Meta:
        db_table = 'kelas'

    def __str__(self):
        return f'{self.nama_kelas} - {self.tahun_ajaran}'


class Materi(models.Model):
    id_materi = models.AutoField(primary_key=True)
    kelas = models.ForeignKey(
        Kelas, on_delete=models.CASCADE, related_name='daftar_materi'
    )
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True, null=True)
    file_materi = models.FileField(upload_to='materi/', blank=True, null=True)
    tanggal_upload = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'materi'

    def __str__(self):
        return self.judul


class Tugas(models.Model):
    id_tugas = models.AutoField(primary_key=True)
    kelas = models.ForeignKey(
        Kelas, on_delete=models.CASCADE, related_name='daftar_tugas'
    )
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True, null=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    batas_waktu = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'tugas'

    def __str__(self):
        return self.judul


class PengumpulanTugas(models.Model):
    id_pengumpulan = models.AutoField(primary_key=True)
    tugas = models.ForeignKey(
        Tugas, on_delete=models.CASCADE, related_name='pengumpulan'
    )
    peserta = models.ForeignKey(
        Pengguna, on_delete=models.CASCADE, related_name='pengumpulan_tugas'
    )
    file_jawaban = models.FileField(upload_to='pengumpulan_tugas/', blank=True, null=True)
    catatan = models.TextField(blank=True, null=True)
    waktu_kumpul = models.DateTimeField(auto_now_add=True)
    nilai_tugas = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)

    class Meta:
        db_table = 'pengumpulan_tugas'

    def __str__(self):
        return f'{self.peserta.nama} - {self.tugas.judul}'


class KategoriKuis(models.Model):
    id_kategori = models.AutoField(primary_key=True)
    nama_kategori = models.CharField(max_length=100)

    class Meta:
        db_table = 'kategori_kuis'

    def __str__(self):
        return self.nama_kategori


class Kuis(models.Model):
    TIPE_EVALUASI_CHOICES = [
        ('kuis', 'Kuis'),
        ('ujian', 'Ujian'),
    ]
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('publish', 'Publish'),
        ('selesai', 'Selesai'),
    ]

    id_kuis = models.AutoField(primary_key=True)
    kategori = models.ForeignKey(
        KategoriKuis, on_delete=models.SET_NULL, null=True, blank=True, related_name='daftar_kuis'
    )
    pengguna = models.ForeignKey(
        Pengguna, on_delete=models.CASCADE, related_name='kuis_dibuat'
    )
    kelas = models.ForeignKey(
        Kelas, on_delete=models.CASCADE, related_name='daftar_kuis'
    )
    tipe_evaluasi = models.CharField(
        max_length=20, choices=TIPE_EVALUASI_CHOICES, default='kuis'
    )
    judul_kuis = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True, null=True)
    durasi = models.PositiveIntegerField(help_text='Durasi dalam menit', default=30)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    status_kuis = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')

    class Meta:
        db_table = 'kuis'

    def __str__(self):
        return self.judul_kuis


class Soal(models.Model):
    JENIS_SOAL_CHOICES = [
        ('pilihan_ganda', 'Pilihan Ganda'),
        ('essay', 'Essay'),
        ('benar_salah', 'Benar/Salah'),
    ]

    id_soal = models.AutoField(primary_key=True)
    kuis = models.ForeignKey(
        Kuis, on_delete=models.CASCADE, related_name='daftar_soal'
    )
    pertanyaan = models.TextField()
    jenis_soal = models.CharField(
        max_length=20, choices=JENIS_SOAL_CHOICES, default='pilihan_ganda'
    )
    poin = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'soal'

    def __str__(self):
        return f'Soal {self.id_soal} - {self.kuis.judul_kuis}'


class PilihanJawaban(models.Model):
    id_pilihan = models.AutoField(primary_key=True)
    soal = models.ForeignKey(
        Soal, on_delete=models.CASCADE, related_name='pilihan_jawaban'
    )
    teks_pilihan = models.TextField()
    is_benar = models.BooleanField(default=False)

    class Meta:
        db_table = 'pilihan_jawaban'

    def __str__(self):
        return self.teks_pilihan[:50]


class HasilKuis(models.Model):
    STATUS_CHOICES = [
        ('berlangsung', 'Berlangsung'),
        ('selesai', 'Selesai'),
        ('dinilai', 'Dinilai'),
    ]

    id_hasil = models.AutoField(primary_key=True)
    pengguna = models.ForeignKey(
        Pengguna, on_delete=models.CASCADE, related_name='hasil_kuis'
    )
    kuis = models.ForeignKey(
        Kuis, on_delete=models.CASCADE, related_name='hasil_kuis'
    )
    tanggal_mulai = models.DateTimeField(auto_now_add=True)
    tanggal_selesai = models.DateTimeField(blank=True, null=True)
    nilai = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='berlangsung')

    class Meta:
        db_table = 'hasil_kuis'

    def __str__(self):
        return f'{self.pengguna.nama} - {self.kuis.judul_kuis}'


class JawabanPeserta(models.Model):
    id_jawaban = models.AutoField(primary_key=True)
    hasil = models.ForeignKey(
        HasilKuis, on_delete=models.CASCADE, related_name='jawaban_peserta'
    )
    soal = models.ForeignKey(
        Soal, on_delete=models.CASCADE, related_name='jawaban_peserta'
    )
    pilihan = models.ForeignKey(
        PilihanJawaban, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='jawaban_peserta',
    )
    jawaban_teks = models.TextField(blank=True, null=True)
    is_benar = models.BooleanField(blank=True, null=True)
    poin_didapat = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        db_table = 'jawaban_peserta'

    def __str__(self):
        return f'Jawaban {self.id_jawaban} - Soal {self.soal_id}'


class Penilaian(models.Model):
    id_penilaian = models.AutoField(primary_key=True)
    peserta = models.ForeignKey(
        Pengguna, on_delete=models.CASCADE, related_name='penilaian'
    )
    kelas = models.ForeignKey(
        Kelas, on_delete=models.CASCADE, related_name='penilaian'
    )
    nilai_tugas = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    nilai_kuis_ujian = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    nilai_akhir = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    predikat = models.CharField(max_length=2, blank=True, null=True)

    class Meta:
        db_table = 'penilaian'
        unique_together = ('peserta', 'kelas')

    def __str__(self):
        return f'{self.peserta.nama} - {self.kelas.nama_kelas}: {self.nilai_akhir}'


class Pengumuman(models.Model):
    id_pengumuman = models.AutoField(primary_key=True)
    pengguna = models.ForeignKey(
        Pengguna, on_delete=models.CASCADE, related_name='pengumuman'
    )
    kelas = models.ForeignKey(
        Kelas, on_delete=models.CASCADE, related_name='pengumuman'
    )
    judul = models.CharField(max_length=200)
    isi = models.TextField()
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'pengumuman'
        ordering = ['-tanggal_dibuat']

    def __str__(self):
        return self.judul


class Diskusi(models.Model):
    id_diskusi = models.AutoField(primary_key=True)
    kelas = models.ForeignKey(
        Kelas, on_delete=models.CASCADE, related_name='diskusi'
    )
    pengguna = models.ForeignKey(
        Pengguna, on_delete=models.CASCADE, related_name='diskusi'
    )
    induk = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True, related_name='balasan'
    )
    topik = models.CharField(max_length=200, blank=True, null=True)
    pesan = models.TextField()
    waktu_kirim = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'diskusi'
        ordering = ['waktu_kirim']

    def __str__(self):
        return self.topik or f'Balasan #{self.id_diskusi}'