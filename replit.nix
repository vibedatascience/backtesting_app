{pkgs}: {
  deps = [
    pkgs.nodejs
    pkgs.geckodriver
    pkgs.firefox
    pkgs.glibcLocales
  ];
}
