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

%conf
%cmake -G Ninja

%build
%ninja_build -C build

%pgo
qpdf=build/qpdf/qpdf
if [ ! -x "$qpdf" ]; then
	echo "PGO: instrumented qpdf not found" >&2
	find build -type f -name qpdf || true
	exit 1
fi
export LD_LIBRARY_PATH="$PWD/build/libqpdf${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
train=$(mktemp -d)
trap 'rm -rf "$train"' EXIT
cat > "$train/mini.pdf" << 'ENDPDF'
%%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Count 1 /Kids [3 0 R] >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200]
   /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 37 >>
stream
BT /F1 18 Tf 40 100 Td (Hello) Tj ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000244 00000 n 
0000000330 00000 n 
trailer
<< /Size 6 /Root 1 0 R >>
startxref
400
%%%%EOF
ENDPDF
"$qpdf" --check "$train/mini.pdf"
"$qpdf" --qdf "$train/mini.pdf" "$train/out.qdf"
"$qpdf" --check "$train/out.qdf"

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
