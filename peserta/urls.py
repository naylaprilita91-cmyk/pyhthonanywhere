from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PenggunaViewSet,
    MataKuliahViewSet,
    KelasViewSet,
    MateriViewSet,
    TugasViewSet,
    PengumpulanTugasViewSet,
    KategoriKuisViewSet,
    KuisViewSet,
    SoalViewSet,
    PilihanJawabanViewSet,
    HasilKuisViewSet,
    JawabanPesertaViewSet,
    PenilaianViewSet,
    PengumumanViewSet,
    DiskusiViewSet,
)

router = DefaultRouter()
router.register(r'pengguna', PenggunaViewSet, basename='pengguna')
router.register(r'mata-kuliah', MataKuliahViewSet, basename='mata-kuliah')
router.register(r'kelas', KelasViewSet, basename='kelas')
router.register(r'materi', MateriViewSet, basename='materi')
router.register(r'tugas', TugasViewSet, basename='tugas')
router.register(r'pengumpulan-tugas', PengumpulanTugasViewSet, basename='pengumpulan-tugas')
router.register(r'kategori-kuis', KategoriKuisViewSet, basename='kategori-kuis')
router.register(r'kuis', KuisViewSet, basename='kuis')
router.register(r'soal', SoalViewSet, basename='soal')
router.register(r'pilihan-jawaban', PilihanJawabanViewSet, basename='pilihan-jawaban')
router.register(r'hasil-kuis', HasilKuisViewSet, basename='hasil-kuis')
router.register(r'jawaban-peserta', JawabanPesertaViewSet, basename='jawaban-peserta')
router.register(r'penilaian', PenilaianViewSet, basename='penilaian')
router.register(r'pengumuman', PengumumanViewSet, basename='pengumuman')
router.register(r'diskusi', DiskusiViewSet, basename='diskusi')

urlpatterns = [
    path('', include(router.urls)),
]