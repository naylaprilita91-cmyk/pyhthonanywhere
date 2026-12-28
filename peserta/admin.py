from django.contrib import admin
from django.contrib.auth.hashers import make_password

from .models import (
    Pengguna,
    MataKuliah,
    Kelas,
    Materi,
    Tugas,
    PengumpulanTugas,
    KategoriKuis,
    Kuis,
    Soal,
    PilihanJawaban,
    HasilKuis,
    JawabanPeserta,
    Penilaian,
    Pengumuman,
    Diskusi,
)


# ---------------------------------------------------------------------------
# Inline
# ---------------------------------------------------------------------------

class SoalInline(admin.TabularInline):
    model = Soal
    extra = 0
    show_change_link = True


class PilihanJawabanInline(admin.TabularInline):
    model = PilihanJawaban
    extra = 2


class JawabanPesertaInline(admin.TabularInline):
    model = JawabanPeserta
    extra = 0
    readonly_fields = ('soal', 'pilihan', 'jawaban_teks', 'is_benar')


# ---------------------------------------------------------------------------
# Pengguna & akademik
# ---------------------------------------------------------------------------

@admin.register(Pengguna)
class PenggunaAdmin(admin.ModelAdmin):
    list_display = ('id_pengguna', 'nama', 'email', 'role', 'tanggal_daftar')
    list_filter = ('role',)
    search_fields = ('nama', 'email')
    ordering = ('id_pengguna',)

    def save_model(self, request, obj, form, change):
        # Hash password jika baru dibuat atau field password diubah
        if not change or 'password' in form.changed_data:
            obj.password = make_password(obj.password)
        super().save_model(request, obj, form, change)


@admin.register(MataKuliah)
class MataKuliahAdmin(admin.ModelAdmin):
    list_display = ('id_mk', 'kode_mk', 'nama_mk', 'sks')
    search_fields = ('kode_mk', 'nama_mk')


@admin.register(Kelas)
class KelasAdmin(admin.ModelAdmin):
    list_display = ('id_kelas', 'nama_kelas', 'mata_kuliah', 'pengajar', 'tahun_ajaran')
    list_filter = ('tahun_ajaran', 'mata_kuliah')
    search_fields = ('nama_kelas', 'mata_kuliah__nama_mk', 'pengajar__nama')
    autocomplete_fields = ('mata_kuliah', 'pengajar')


@admin.register(Materi)
class MateriAdmin(admin.ModelAdmin):
    list_display = ('id_materi', 'judul', 'kelas', 'tanggal_upload')
    list_filter = ('kelas',)
    search_fields = ('judul',)


@admin.register(Tugas)
class TugasAdmin(admin.ModelAdmin):
    list_display = ('id_tugas', 'judul', 'kelas', 'batas_waktu', 'tanggal_dibuat')
    list_filter = ('kelas',)
    search_fields = ('judul',)


@admin.register(PengumpulanTugas)
class PengumpulanTugasAdmin(admin.ModelAdmin):
    list_display = ('id_pengumpulan', 'tugas', 'peserta', 'waktu_kumpul', 'nilai_tugas')
    list_filter = ('tugas',)
    search_fields = ('peserta__nama', 'tugas__judul')


# ---------------------------------------------------------------------------
# Kuis & ujian
# ---------------------------------------------------------------------------

@admin.register(KategoriKuis)
class KategoriKuisAdmin(admin.ModelAdmin):
    list_display = ('id_kategori', 'nama_kategori')
    search_fields = ('nama_kategori',)


@admin.register(Kuis)
class KuisAdmin(admin.ModelAdmin):
    list_display = (
        'id_kuis', 'judul_kuis', 'kategori', 'kelas',
        'tipe_evaluasi', 'durasi', 'status_kuis', 'tanggal_dibuat',
    )
    list_filter = ('tipe_evaluasi', 'status_kuis', 'kategori', 'kelas')
    search_fields = ('judul_kuis', 'deskripsi')
    inlines = [SoalInline]


@admin.register(Soal)
class SoalAdmin(admin.ModelAdmin):
    list_display = ('id_soal', 'kuis', 'jenis_soal', 'poin')
    list_filter = ('jenis_soal', 'kuis')
    search_fields = ('pertanyaan',)
    inlines = [PilihanJawabanInline]


@admin.register(PilihanJawaban)
class PilihanJawabanAdmin(admin.ModelAdmin):
    list_display = ('id_pilihan', 'soal', 'teks_pilihan', 'is_benar')
    list_filter = ('is_benar',)
    search_fields = ('teks_pilihan',)


@admin.register(HasilKuis)
class HasilKuisAdmin(admin.ModelAdmin):
    list_display = (
        'id_hasil', 'pengguna', 'kuis', 'nilai',
        'status', 'tanggal_mulai', 'tanggal_selesai',
    )
    list_filter = ('status', 'kuis')
    search_fields = ('pengguna__nama', 'kuis__judul_kuis')
    inlines = [JawabanPesertaInline]


@admin.register(JawabanPeserta)
class JawabanPesertaAdmin(admin.ModelAdmin):
    list_display = ('id_jawaban', 'hasil', 'soal', 'pilihan', 'is_benar', 'poin_didapat')
    list_filter = ('is_benar',)


# ---------------------------------------------------------------------------
# Penilaian, pengumuman, diskusi
# ---------------------------------------------------------------------------

@admin.register(Penilaian)
class PenilaianAdmin(admin.ModelAdmin):
    list_display = (
        'id_penilaian', 'peserta', 'kelas', 'nilai_tugas',
        'nilai_kuis_ujian', 'nilai_akhir', 'predikat',
    )
    list_filter = ('kelas', 'predikat')
    search_fields = ('peserta__nama',)


@admin.register(Pengumuman)
class PengumumanAdmin(admin.ModelAdmin):
    list_display = ('id_pengumuman', 'judul', 'kelas', 'pengguna', 'tanggal_dibuat')
    list_filter = ('kelas',)
    search_fields = ('judul', 'isi')


@admin.register(Diskusi)
class DiskusiAdmin(admin.ModelAdmin):
    list_display = ('id_diskusi', 'topik', 'kelas', 'pengguna', 'induk', 'waktu_kirim')
    list_filter = ('kelas',)
    search_fields = ('topik', 'pesan')