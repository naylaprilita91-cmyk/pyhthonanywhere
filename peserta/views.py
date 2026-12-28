from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.db.models import Avg, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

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
from .serializers import (
    PenggunaSerializer,
    MataKuliahSerializer,
    KelasSerializer,
    MateriSerializer,
    TugasSerializer,
    PengumpulanTugasSerializer,
    KategoriKuisSerializer,
    KuisSerializer,
    SoalSerializer,
    PilihanJawabanSerializer,
    HasilKuisSerializer,
    JawabanPesertaSerializer,
    PenilaianSerializer,
    PengumumanSerializer,
    DiskusiSerializer,
)


class FilterQueryParamsMixin:
    """
    Filter queryset berdasarkan query param, contoh: /kelas/?pengajar=3
    Isi `filter_fields` di tiap ViewSet dengan nama field yang boleh difilter.
    """
    filter_fields = []

    def get_queryset(self):
        queryset = super().get_queryset()
        filters = {}
        for field in self.filter_fields:
            value = self.request.query_params.get(field)
            if value not in (None, ''):
                filters[field] = value
        return queryset.filter(**filters) if filters else queryset


# ---------------------------------------------------------------------------
# Pengguna & akademik
# ---------------------------------------------------------------------------

ROLE_ALIASES = {
    'mahasiswa': 'peserta',
    'peserta': 'peserta',
    'dosen': 'pengajar',
    'pengajar': 'pengajar',
}


def normalize_role(role_value):
    if not role_value:
        return 'peserta'
    key = str(role_value).strip().lower()
    return ROLE_ALIASES.get(key, key)


class PenggunaViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Pengguna.objects.all().order_by('id_pengguna')
    serializer_class = PenggunaSerializer
    filter_fields = ['role']

    def perform_create(self, serializer):
        password = serializer.validated_data.get('password', '')
        role = normalize_role(serializer.validated_data.get('role'))
        serializer.save(
            password=make_password(password) if password else '',
            role=role,
        )

    def perform_update(self, serializer):
        password = serializer.validated_data.get('password')
        update_kwargs = {}
        if password:
            update_kwargs['password'] = make_password(password)
        if 'role' in serializer.validated_data:
            update_kwargs['role'] = normalize_role(serializer.validated_data.get('role'))
        serializer.save(**update_kwargs)

    @action(detail=False, methods=['post'], url_path='register')
    def register(self, request):
        """
        Registrasi akun baru.
        Body: {"nama": "...", "email": "...", "password": "...", "role": "peserta" | "pengajar" | "Mahasiswa"}
        """
        nama = (request.data.get('nama') or '').strip()
        email = (request.data.get('email') or '').strip().lower()
        password = request.data.get('password') or ''
        role = normalize_role(request.data.get('role'))

        if not nama or not email or not password:
            return Response(
                {'detail': 'Nama, email, dan password wajib diisi.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(password) < 6:
            return Response(
                {'detail': 'Password minimal 6 karakter.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if Pengguna.objects.filter(email__iexact=email).exists():
            return Response(
                {'detail': 'Email sudah terdaftar.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        pengguna = Pengguna.objects.create(
            nama=nama,
            email=email,
            password=make_password(password),
            role=role,
        )
        return Response(
            PenggunaSerializer(pengguna).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=['post'], url_path='login')
    def login(self, request):
        """
        Login menggunakan email dan password.
        Body: {"email": "...", "password": "..."}
        """
        email = (request.data.get('email') or '').strip().lower()
        password = request.data.get('password') or ''

        if not email or not password:
            return Response(
                {'detail': 'Email dan password wajib diisi.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        pengguna = Pengguna.objects.filter(email__iexact=email).first()
        if not pengguna or not check_password(password, pengguna.password):
            return Response(
                {'detail': 'Email atau password salah.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        return Response(
            PenggunaSerializer(pengguna).data,
            status=status.HTTP_200_OK,
        )


class MataKuliahViewSet(viewsets.ModelViewSet):
    queryset = MataKuliah.objects.all().order_by('id_mk')
    serializer_class = MataKuliahSerializer


class KelasViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Kelas.objects.select_related('mata_kuliah', 'pengajar').order_by('id_kelas')
    serializer_class = KelasSerializer
    filter_fields = ['mata_kuliah', 'pengajar', 'tahun_ajaran']


class MateriViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Materi.objects.all().order_by('-id_materi')
    serializer_class = MateriSerializer
    filter_fields = ['kelas']


class TugasViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Tugas.objects.all().order_by('-id_tugas')
    serializer_class = TugasSerializer
    filter_fields = ['kelas']


class PengumpulanTugasViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = PengumpulanTugas.objects.select_related('peserta').order_by('-waktu_kumpul')
    serializer_class = PengumpulanTugasSerializer
    filter_fields = ['tugas', 'peserta']


# ---------------------------------------------------------------------------
# Kuis & ujian
# ---------------------------------------------------------------------------

class KategoriKuisViewSet(viewsets.ModelViewSet):
    queryset = KategoriKuis.objects.all().order_by('id_kategori')
    serializer_class = KategoriKuisSerializer


class KuisViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = (
        Kuis.objects
        .select_related('kategori', 'pengguna')
        .prefetch_related('daftar_soal__pilihan_jawaban')
        .order_by('-tanggal_dibuat')
    )
    serializer_class = KuisSerializer
    filter_fields = ['kelas', 'kategori', 'pengguna', 'tipe_evaluasi', 'status_kuis']


class SoalViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Soal.objects.prefetch_related('pilihan_jawaban').order_by('id_soal')
    serializer_class = SoalSerializer
    filter_fields = ['kuis', 'jenis_soal']


class PilihanJawabanViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = PilihanJawaban.objects.all().order_by('id_pilihan')
    serializer_class = PilihanJawabanSerializer
    filter_fields = ['soal']


class HasilKuisViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = (
        HasilKuis.objects
        .select_related('pengguna', 'kuis')
        .prefetch_related('jawaban_peserta')
        .order_by('-tanggal_mulai')
    )
    serializer_class = HasilKuisSerializer
    filter_fields = ['pengguna', 'kuis', 'status']

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """
        Kirim semua jawaban peserta sekaligus lalu hitung nilai otomatis.

        Body:
        {
          "jawaban": [
            {"soal": 1, "pilihan": 3},
            {"soal": 2, "jawaban_teks": "jawaban essay"}
          ]
        }
        Soal pilihan ganda dinilai otomatis; soal essay bernilai 0
        sampai dinilai manual oleh pengajar.
        """
        hasil = self.get_object()
        if hasil.status != 'berlangsung':
            return Response(
                {'detail': 'Kuis ini sudah diselesaikan.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        daftar_jawaban = request.data.get('jawaban', [])
        if not isinstance(daftar_jawaban, list):
            return Response(
                {'detail': "Field 'jawaban' harus berupa list."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            hasil.jawaban_peserta.all().delete()
            total_poin = 0

            for item in daftar_jawaban:
                soal = get_object_or_404(Soal, pk=item.get('soal'), kuis=hasil.kuis)
                pilihan = None
                benar = None
                poin = 0

                if item.get('pilihan'):
                    pilihan = get_object_or_404(PilihanJawaban, pk=item['pilihan'], soal=soal)
                    benar = pilihan.is_benar
                    poin = soal.poin if benar else 0

                JawabanPeserta.objects.create(
                    hasil=hasil,
                    soal=soal,
                    pilihan=pilihan,
                    jawaban_teks=item.get('jawaban_teks'),
                    is_benar=benar,
                    poin_didapat=poin,
                )
                total_poin += poin

            poin_maksimal = hasil.kuis.daftar_soal.aggregate(total=Sum('poin'))['total'] or 0
            ada_essay = hasil.kuis.daftar_soal.filter(jenis_soal='essay').exists()

            hasil.nilai = round(total_poin / poin_maksimal * 100, 2) if poin_maksimal else 0
            hasil.tanggal_selesai = timezone.now()
            hasil.status = 'selesai' if ada_essay else 'dinilai'
            hasil.save()

        return Response(self.get_serializer(hasil).data)


class JawabanPesertaViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = JawabanPeserta.objects.all().order_by('id_jawaban')
    serializer_class = JawabanPesertaSerializer
    filter_fields = ['hasil', 'soal']


# ---------------------------------------------------------------------------
# Penilaian, pengumuman, diskusi
# ---------------------------------------------------------------------------

def hitung_predikat(nilai):
    if nilai >= 85:
        return 'A'
    if nilai >= 70:
        return 'B'
    if nilai >= 55:
        return 'C'
    if nilai >= 40:
        return 'D'
    return 'E'


class PenilaianViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Penilaian.objects.select_related('peserta', 'kelas').order_by('id_penilaian')
    serializer_class = PenilaianSerializer
    filter_fields = ['peserta', 'kelas']

    BOBOT_TUGAS = 0.4
    BOBOT_KUIS_UJIAN = 0.6

    @action(detail=False, methods=['post'])
    def hitung(self, request):
        """
        Hitung nilai akhir seorang peserta di sebuah kelas dari rata-rata
        nilai tugas dan rata-rata nilai kuis/ujian (bobot 40% : 60%).

        Body: {"peserta": 1, "kelas": 2}
        """
        peserta_id = request.data.get('peserta')
        kelas_id = request.data.get('kelas')
        if not peserta_id or not kelas_id:
            return Response(
                {'detail': "Field 'peserta' dan 'kelas' wajib diisi."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        peserta = get_object_or_404(Pengguna, pk=peserta_id)
        kelas = get_object_or_404(Kelas, pk=kelas_id)

        rata_tugas = PengumpulanTugas.objects.filter(
            peserta=peserta, tugas__kelas=kelas, nilai_tugas__isnull=False
        ).aggregate(rata=Avg('nilai_tugas'))['rata'] or 0

        rata_kuis = HasilKuis.objects.filter(
            pengguna=peserta, kuis__kelas=kelas, nilai__isnull=False
        ).aggregate(rata=Avg('nilai'))['rata'] or 0

        nilai_tugas = round(float(rata_tugas), 2)
        nilai_kuis_ujian = round(float(rata_kuis), 2)
        nilai_akhir = round(
            nilai_tugas * self.BOBOT_TUGAS + nilai_kuis_ujian * self.BOBOT_KUIS_UJIAN, 2
        )

        penilaian, _ = Penilaian.objects.update_or_create(
            peserta=peserta,
            kelas=kelas,
            defaults={
                'nilai_tugas': nilai_tugas,
                'nilai_kuis_ujian': nilai_kuis_ujian,
                'nilai_akhir': nilai_akhir,
                'predikat': hitung_predikat(nilai_akhir),
            },
        )
        return Response(self.get_serializer(penilaian).data)


class PengumumanViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Pengumuman.objects.select_related('pengguna').order_by('-tanggal_dibuat')
    serializer_class = PengumumanSerializer
    filter_fields = ['kelas', 'pengguna']


class DiskusiViewSet(FilterQueryParamsMixin, viewsets.ModelViewSet):
    queryset = Diskusi.objects.select_related('pengguna').order_by('waktu_kirim')
    serializer_class = DiskusiSerializer
    filter_fields = ['kelas', 'pengguna', 'induk']

    @action(detail=False, methods=['get'])
    def topik(self, request):
        """Daftar topik utama (bukan balasan), contoh: /diskusi/topik/?kelas=1"""
        queryset = self.filter_queryset(self.get_queryset()).filter(induk__isnull=True)
        kelas = request.query_params.get('kelas')
        if kelas:
            queryset = queryset.filter(kelas=kelas)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)