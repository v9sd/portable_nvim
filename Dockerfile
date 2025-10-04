# The most part of this file copyed from this article -> https://habr.com/ru/articles/925174/
FROM debian
# Update & upgrade packages
RUN apt-get update 
RUN apt-get upgrade -y

# Install dependencies for nvim building
RUN apt install -y \
    ninja-build gettext cmake unzip curl git \
    python3 python3-pip python3-venv \
    nodejs npm \
    ripgrep fzf

# Install neovim from sources
RUN git clone https://github.com/neovim/neovim.git /tmp/neovim && \
    cd /tmp/neovim && \
    git checkout stable && \
    make CMAKE_BUILD_TYPE=Release && \
    make install

# Python и Node tooling
RUN apt install -y python3-pynvim

# Create user with home directory
#TODO!: remove home directory
RUN useradd -ms /bin/bash user
USER user
ENV HOME=/home/user
WORKDIR /home/user

# Create nvim config directory for user
RUN mkdir -p "/home/user/.config/nvim/autoload"

COPY  .config/nvim/autoload/plug.vim "/home/user/.config/nvim/autoload/"
COPY  .config/nvim/init.vim "/home/user/.config/nvim/"

RUN nvim "+PlugInstall" "+qa"

CMD ["bash"]
