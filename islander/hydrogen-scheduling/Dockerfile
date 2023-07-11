FROM python:3.10

WORKDIR /usr/src/app/
COPY ./ ./hydrogen-scheduling

# Install base utilities
RUN apt-get update \
    && apt-get install -y build-essential \
    && apt-get install -y wget \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install miniconda
ENV CONDA_DIR /opt/conda
RUN wget --quiet https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O ~/miniconda.sh && \
    /bin/bash ~/miniconda.sh -b -p /opt/conda

# Put conda in path so we can use conda activate
ENV PATH=$CONDA_DIR/bin:$PATH

# Intall libraries
RUN pip install --no-cache-dir --upgrade -r ./hydrogen-scheduling/requirements.txt
RUN conda install -c conda-forge scip


RUN mkdir -p ./hydrogen-scheduling/var/log/hydrogen-scheduling
WORKDIR /usr/src/app/hydrogen-scheduling

ENTRYPOINT ["python3", "-u", "Call_optimizer_json.py"]