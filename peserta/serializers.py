from rest_framework import serializers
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


class PenggunaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pengguna
        fields = ['id_pengguna', 'nama', 'email', 'password', 'role', 'tanggal_daftar']
        extra_kwargs = {
            'password': {'write_only': True},
            'tanggal_daftar': {'read_only': True},
        }


class MataKuliahSerializer(serializers.ModelSerializer):
    class Meta:
        model = MataKuliah
        fields = '__all__'


class KelasSerializer(serializers.ModelSerializer):
    nama_mk = serializers.CharField(source='mata_kuliah.nama_mk', read_only=True)
    nama_pengajar = serializers.CharField(source='pengajar.nama', read_only=True)

    class Meta:
        model = Kelas
        fields = [
            'id_kelas',
            'mata_kuliah',
            'nama_mk',
            'pengajar',
            'nama_pengajar',
            'nama_kelas',
            'tahun_ajaran',
        ]


class MateriSerializer(serializers.ModelSerializer):
    class Meta:
        model = Materi
        fields = '__all__'


class TugasSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tugas
        fields = '__all__'


class PengumpulanTugasSerializer(serializers.ModelSerializer):
    nama_peserta = serializers.CharField(source='peserta.nama', read_only=True)

    class Meta:
        model = PengumpulanTugas
        fields = [
            'id_pengumpulan',
            'tugas',
            'peserta',
            'nama_peserta',
            'file_jawaban',
            'catatan',
            'waktu_kumpul',
            'nilai_tugas',
        ]


class KategoriKuisSerializer(serializers.ModelSerializer):
    class Meta:
        model = KategoriKuis
        fields = '__all__'


class PilihanJawabanSerializer(serializers.ModelSerializer):
    class Meta:
        model = PilihanJawaban
        fields = '__all__'


class SoalSerializer(serializers.ModelSerializer):
    pilihan_jawaban = PilihanJawabanSerializer(many=True, read_only=True)

    class Meta:
        model = Soal
        fields = ['id_soal', 'kuis', 'pertanyaan', 'jenis_soal', 'poin', 'pilihan_jawaban']


class KuisSerializer(serializers.ModelSerializer):
    daftar_soal = SoalSerializer(many=True, read_only=True)
    nama_kategori = serializers.CharField(source='kategori.nama_kategori', read_only=True)
    nama_pembuat = serializers.CharField(source='pengguna.nama', read_only=True)

    class Meta:
        model = Kuis
        fields = [
            'id_kuis',
            'kategori',
            'nama_kategori',
            'pengguna',
            'nama_pembuat',
            'kelas',
            'tipe_evaluasi',
            'judul_kuis',
            'deskripsi',
            'durasi',
            'tanggal_dibuat',
            'status_kuis',
            'daftar_soal',
        ]


class JawabanPesertaSerializer(serializers.ModelSerializer):
    class Meta:
        model = JawabanPeserta
        fields = '__all__'


class HasilKuisSerializer(serializers.ModelSerializer):
    jawaban_peserta = JawabanPesertaSerializer(many=True, read_only=True)
    nama_peserta = serializers.CharField(source='pengguna.nama', read_only=True)
    judul_kuis = serializers.CharField(source='kuis.judul_kuis', read_only=True)

    class Meta:
        model = HasilKuis
        fields = [
            'id_hasil',
            'pengguna',
            'nama_peserta',
            'kuis',
            'judul_kuis',
            'tanggal_mulai',
            'tanggal_selesai',
            'nilai',
            'status',
            'jawaban_peserta',
        ]


class PenilaianSerializer(serializers.ModelSerializer):
    nama_peserta = serializers.CharField(source='peserta.nama', read_only=True)
    nama_kelas = serializers.CharField(source='kelas.nama_kelas', read_only=True)

    class Meta:
        model = Penilaian
        fields = [
            'id_penilaian',
            'peserta',
            'nama_peserta',
            'kelas',
            'nama_kelas',
            'nilai_tugas',
            'nilai_kuis_ujian',
            'nilai_akhir',
            'predikat',
        ]


class PengumumanSerializer(serializers.ModelSerializer):
    nama_pembuat = serializers.CharField(source='pengguna.nama', read_only=True)

    class Meta:
        model = Pengumuman
        fields = [
            'id_pengumuman',
            'pengguna',
            'nama_pembuat',
            'kelas',
            'judul',
            'isi',
            'tanggal_dibuat',
        ]


class DiskusiSerializer(serializers.ModelSerializer):
    nama_pengirim = serializers.CharField(source='pengguna.nama', read_only=True)

    class Meta:
        model = Diskusi
        fields = [
            'id_diskusi',
            'kelas',
            'pengguna',
            'nama_pengirim',
            'induk',
            'topik',
            'pesan',
            'waktu_kirim',
        ]