function babel
    if test (count $argv) -gt 0
        babelfish < $argv[1] | source
    else
        babelfish | source
    end
end
