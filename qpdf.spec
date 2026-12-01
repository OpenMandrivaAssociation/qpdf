%define major 30
%define libname %mklibname qpdf
%define devname %mklibname qpdf -d

Summary:	Inspect and manipulate PDF files
Name:		qpdf
Version:	12.4.2
Release:	1
Group:		Office
License:	Artistic
Url:		https://sourceforge.net/projects/qpdf/
Source0:	http://sourceforge.net/projects/qpdf/files/qpdf/%{version}/%{name}-%{version}.tar.gz
BuildRequires:	pkgconfig(libpcre)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	pkgconfig(libjpeg)
BuildRequires:	cmake ninja

%description
QPDF is a C++ library and set of programs that inspect and manipulate
the structure of PDF files. It can encrypt and linearize files, expose
the internals of a PDF file, and do many other operations useful to end
users and PDF developers.

%package -n	%{libname}
Summary:	Inspect and manipulate PDF files library
Group:		System/Libraries

%description -n %{libname}
QPDF is a C++ library and set of programs that inspect and manipulate
the structure of PDF files. It can encrypt and linearize files, expose
the internals of a PDF file, and do many other operations useful to end
users and PDF developers.

%package -n	%{devname}
Summary:	Development library and header files for the qpdf library
Group:		Development/C
Requires:	%{libname} = %{version}-%{release}
Requires:	%{name} = %{version}-%{release}
Provides:	%{name}-devel = %{version}-%{release}

%description -n %{devname}
Devel package for %{name}

%prep
%autosetup -p1
%cmake -G Ninja

%build
%ninja_build -C build

%pgo
qpdf=
for cand in ./build/qpdf/qpdf ./build/bin/qpdf; do
	if [ -x "$cand" ]; then
		qpdf=$cand
		break
	fi
done
if [ -z "$qpdf" ]; then
	qpdf=$(find build -type f -name qpdf -perm -111 2>/dev/null | head -1)
fi
if [ -z "$qpdf" ]; then
	echo "PGO: instrumented qpdf not found" >&2
	find . -type f -name qpdf || true
	exit 1
fi
train=$(mktemp -d)
trap 'rm -rf "$train"' EXIT
python -c 'p=chr(37); open("'"$train"'/mini.pdf","w").write(p+"PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Count 1/Kids[3 0 R]>>endobj\n3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\ntrailer<</Size 4/Root 1 0 R>>\n"+p+p+"EOF\n")'
"$qpdf" --qdf "$train/mini.pdf" "$train/out.pdf" || [ $? -eq 3 ]
"$qpdf" --json "$train/out.pdf" > "$train/out.json"

%install
%ninja_install -C build

%files
%doc Artistic-2.0 ChangeLog README*
%{_bindir}/fix-qdf
%{_bindir}/%{name}
%{_bindir}/zlib-flate
%{_mandir}/man1/fix-qdf.1.*
%{_mandir}/man1/qpdf.1.*
%{_mandir}/man1/zlib-flate.1.*

%files -n %{libname}
%{_libdir}/libqpdf.so.%{major}*

%files -n %{devname}
%doc %{_docdir}/qpdf
%{_includedir}/%{name}/*.h
%{_includedir}/%{name}/*.hh
%{_libdir}/libqpdf.so
%{_libdir}/pkgconfig/libqpdf.pc
%{_libdir}/cmake/qpdf
