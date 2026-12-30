#!/usr/bin/env bash
set -euo pipefail
node --check _site/assets/js/site.js
bundle exec ruby -r liquid <<'RUBY'
home = File.read('_site/index.html')
abort 'Missing homepage navigation' unless home.match?(%r{/assets/js/(site|main\.min)\.js}) && File.read('_site/assets/js/site.js').include?('updateNav')
puts "Homepage assets: #{home.scan(%r{(?:src|href)=["']([^"']+\.(?:css|js)(?:\?[^"']*)?)["']}).flatten.join(', ')}"
abort 'Missing profile icons' unless home.include?('profile-icon--github')
head = Liquid::Template.parse(File.read('_includes/head/custom.html'))
['$$x^2$$', '\(x\)', '\[x\]', '<script type="math/tex">'].each do |formula|
  abort 'Missing MathJax' unless head.render!('content' => formula).include?('MathJax.js')
end
abort 'Unexpected MathJax' if head.render!('content' => 'Plain text').include?('MathJax.js')
media = Liquid::Template.parse(File.read('_includes/scripts.html'))
abort 'Missing image preview' unless media.render!('content' => '<a href="pic.jpg">').include?('main.min.js')
abort 'Unnecessary media plugins' unless media.render!('content' => '<img src="profile.png">').include?('site.js')
puts "Lightweight script bytes: #{File.size('_site/assets/js/site.js')}"
RUBY
