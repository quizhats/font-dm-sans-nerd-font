cask "font-dm-sans-nerd-font" do
  version "0.0.0"
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"

  url "https://github.com/quizhats/font-dm-sans-nerd-font/releases/download/v#{version}/DMSansNerdFont-v#{version}.zip"
  name "DM Sans Nerd Font"
  desc "DM Sans patched with Nerd Fonts glyphs"
  homepage "https://github.com/quizhats/font-dm-sans-nerd-font"

  livecheck do
    url :url
    strategy :github_latest
  end

  # Standard flavor, all 9 named weights x roman/italic (18 files).
  # Generated from `ls out/*.ttf` after a real build (Task 8 Step 1).
  font "DMSansNerdFont-Black.ttf"
  font "DMSansNerdFont-BlackItalic.ttf"
  font "DMSansNerdFont-Bold.ttf"
  font "DMSansNerdFont-BoldItalic.ttf"
  font "DMSansNerdFont-ExtraBold.ttf"
  font "DMSansNerdFont-ExtraBoldItalic.ttf"
  font "DMSansNerdFont-ExtraLight.ttf"
  font "DMSansNerdFont-ExtraLightItalic.ttf"
  font "DMSansNerdFont-Italic.ttf"
  font "DMSansNerdFont-Light.ttf"
  font "DMSansNerdFont-LightItalic.ttf"
  font "DMSansNerdFont-Medium.ttf"
  font "DMSansNerdFont-MediumItalic.ttf"
  font "DMSansNerdFont-Regular.ttf"
  font "DMSansNerdFont-SemiBold.ttf"
  font "DMSansNerdFont-SemiBoldItalic.ttf"
  font "DMSansNerdFont-Thin.ttf"
  font "DMSansNerdFont-ThinItalic.ttf"
end
