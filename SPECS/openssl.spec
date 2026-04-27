%bcond_with 32bit

Name:           openssl
Version:        3.5.6
Release:        1%{?dist}
Summary:        OpenSSL library for secure communications and encryption
Summary(ru):    Библиотека OpenSSL для обеспечения безопасности и шифрования
License:        Apache-2.0
URL:            https://www.openssl.org
Source0:        https://www.openssl.org/source/%{name}-%{version}.tar.gz

Source1:        rehash_ca_certificates.sh
Source2:        provider_default.cnf
Source3:        distro.cnf
Source4:        user.cnf
Source5:        jitterentropy.c
Source6:        provider_gost.cnf
Source22:       gost_engine.cnf

Patch0:         openssl-cnf.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

Provides:       nxtgn-openssl
Obsoletes:      nxtgn-openssl

Requires:       glibc
Requires:       libgcc
Requires:       %{name}-libs = %{version}-%{release}
Requires:       openssl-gost-engine

%description
OpenSSL is a widely used toolkit implementing SSL/TLS protocols and providing
cryptographic functions such as encryption, digital signatures, and certificate
management. This package includes the main OpenSSL command-line utility.

The build in NiceOS also supports GOST algorithms via open implementations
(GOST R 34.10-2012, GOST R 34.11-2012, GOST 28147-89). It is not a certified
cryptographic protection tool.

%description -l ru
OpenSSL — это широко используемая библиотека и набор утилит для работы с
протоколами SSL/TLS и криптографическими функциями (шифрование, цифровые
подписи, управление сертификатами). Данный пакет содержит основную утилиту
OpenSSL командной строки.

Сборка в NiceOS также поддерживает ГОСТ-алгоритмы шифрования через открытые
реализации (ГОСТ Р 34.10-2012, ГОСТ Р 34.11-2012, ГОСТ 28147-89). Пакет не
является сертифицированным СКЗИ.

%package        libs
Summary:        OpenSSL libraries providing cryptographic functions
Summary(ru):    Библиотеки OpenSSL, предоставляющие криптографические функции
Conflicts:      %{name} < 3.0.8-1
Requires:       bash

%description    libs
This subpackage contains the OpenSSL shared libraries, engines/modules, and the
default configuration needed by applications that use OpenSSL at runtime.

%description -l ru libs
Данный подпакет содержит разделяемые библиотеки OpenSSL, модули/движки и
конфигурацию, необходимые для работы приложений, использующих OpenSSL во время
выполнения.

%package        devel
Summary:        Developer files for OpenSSL
Summary(ru):    Файлы разработчика для OpenSSL
Requires:       %{name} = %{version}-%{release}
Provides:       nxtgn-openssl-devel
Obsoletes:      nxtgn-openssl-devel

%description    devel
This subpackage contains headers and development files required to build
applications against OpenSSL.

%description -l ru devel
Данный подпакет содержит заголовочные файлы и прочие данные, необходимые для
сборки приложений, использующих OpenSSL.

%package        perl
Summary:        Perl bindings for OpenSSL
Summary(ru):    Perl-модули для OpenSSL
Requires:       perl
Requires:       %{name} = %{version}-%{release}
Provides:       nxtgn-openssl-perl
Obsoletes:      nxtgn-openssl-perl

%description    perl
This subpackage contains Perl helper scripts shipped with OpenSSL.

%description -l ru perl
Данный подпакет содержит вспомогательные Perl-скрипты, поставляемые с OpenSSL.

%package        c_rehash
Summary:        A program for updating SSL/TLS certificate symlinks
Summary(ru):    Программа для обновления симлинков SSL/TLS сертификатов
Requires:       %{name} = %{version}-%{release}
Provides:       nxtgn-openssl-c_rehash
Obsoletes:      nxtgn-openssl-c_rehash

%description    c_rehash
This subpackage contains the NiceOS helper script for rebuilding OpenSSL
certificate symlinks.

%description -l ru c_rehash
Данный подпакет содержит вспомогательный скрипт NiceOS для пересоздания
симлинков сертификатов OpenSSL.

%package        docs
Summary:        Documentation for the OpenSSL library
Summary(ru):    Документация для библиотеки OpenSSL
Requires:       %{name} = %{version}-%{release}

%description    docs
This subpackage contains OpenSSL documentation and manual pages.

%description -l ru docs
Данный подпакет содержит документацию и man-страницы OpenSSL.

%if %{with 32bit}
%package_32bit
%endif

%prep
%autosetup -p1

%build
mkdir -pv build64
pushd build64
../config --prefix=/usr         \
         --openssldir=/etc/ssl \
         --libdir=lib          \
         shared                \
         zlib-dynamic
%make_build
popd

%if %{with 32bit}
mkdir -pv build32
pushd build32
../config --prefix=/usr         \
         --openssldir=/etc/ssl \
         --libdir=lib32        \
         shared                \
         zlib-dynamic          \
         linux-x86
popd
%endif

%install
%make64_install

install -p -m 0755 -D %{SOURCE1}  %{buildroot}%{_bindir}/rehash_ca_certificates.sh
install -p -m 0644 -D %{SOURCE2}  %{buildroot}%{_sysconfdir}/ssl/provider_default.cnf
install -p -m 0644 -D %{SOURCE22} %{buildroot}%{_sysconfdir}/ssl/gost_engine.cnf
install -p -m 0644 -D %{SOURCE3}  %{buildroot}%{_sysconfdir}/ssl/distro.cnf
install -p -m 0644 -D %{SOURCE4}  %{buildroot}%{_sysconfdir}/ssl/user.cnf
install -p -m 0644 -D %{SOURCE6}  %{buildroot}%{_sysconfdir}/ssl/provider_gost.cnf

%if %{with 32bit}
%make32_install
%endif

gcc -Wall -Werror -Wextra -O2 -g -fPIC \
    -I%{buildroot}%{_includedir} \
    -L%{buildroot}%{_libdir} -lcrypto \
    -shared \
    -Wl,-e,main \
    -o %{buildroot}%{_libdir}/ossl-modules/jitterentropy.so \
    %{SOURCE5}

%check
%make_build tests

%ldconfig_scriptlets libs

%files
%defattr(-,root,root)
%{_bindir}/%{name}
%{_bindir}/c_rehash

%files libs
%defattr(-,root,root)
%attr(0755,root,root) %{_libdir}/*.so.*
%attr(0755,root,root) %{_libdir}/ossl-modules/legacy.so
%attr(0755,root,root) %{_libdir}/ossl-modules/jitterentropy.so
%attr(0755,root,root) %{_libdir}/engines-3/*

%config(noreplace) %{_sysconfdir}/ssl/openssl.cnf.dist
%config(noreplace) %{_sysconfdir}/ssl/openssl.cnf
%config(noreplace) %{_sysconfdir}/ssl/user.cnf
%config(noreplace) %{_sysconfdir}/ssl/provider_default.cnf
%config(noreplace) %{_sysconfdir}/ssl/gost_engine.cnf
%config(noreplace) %{_sysconfdir}/ssl/distro.cnf
%config(noreplace) %{_sysconfdir}/ssl/provider_gost.cnf

%{_sysconfdir}/ssl/certs
%{_sysconfdir}/ssl/ct_log_list.cnf
%{_sysconfdir}/ssl/ct_log_list.cnf.dist
%{_sysconfdir}/ssl/private

%files devel
%defattr(-,root,root)
%{_includedir}/*
%{_mandir}/man3/*
%{_libdir}/pkgconfig/*.pc
%{_libdir}/*.a
%{_libdir}/*.so
%exclude %{_libdir}/cmake/OpenSSL/*.cmake

%files perl
%defattr(-,root,root)
%{_sysconfdir}/ssl/misc/tsget
%{_sysconfdir}/ssl/misc/tsget.pl
%{_sysconfdir}/ssl/misc/CA.pl

%files c_rehash
%defattr(-,root,root)
%{_bindir}/rehash_ca_certificates.sh

%files docs
%defattr(-,root,root)
%{_docdir}/*
%{_mandir}/man1/*
%{_mandir}/man5/*
%{_mandir}/man7/*

%if %{with 32bit}
%files_32bit
%endif

%changelog
* Mon Apr 27 2026 NiceOS Team <niceos@ncsgp.ru> - 3.5.6-1
- OpenSSL 3.5.6 is a security patch release. CVE-2026-31790 CVE-2026-2673 CVE-2026-28387 CVE-2026-28388 CVE-2026-28389 CVE-2026-28390 CVE-2026-31789
* Wed Feb 25 2026 NiceOS Team <niceos@ncsgp.ru> - 3.5.5-1
- OpenSSL 3.5.5 is a security patch release. The most severe CVE fixed in this
release is High. CVE-2025-11187 CVE-2025-15467 CVE-2025-15468 CVE-2025-15469 CVE-2025-66199 CVE-2025-68160 CVE-2025-69418 CVE-2025-69419 CVE-2025-69420 CVE-2025-69421 CVE-2026-22795 CVE-2026-22796
* Wed Jan 07 2026 NiceOS Team <niceos@ncsgp.ru> - 3.5.4-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
