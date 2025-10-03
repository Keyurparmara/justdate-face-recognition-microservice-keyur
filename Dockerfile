FROM python:3.10 as builder

COPY ./alembic.ini ./poetry.lock ./pyproject.toml /code/
COPY ./.env /code/.env
COPY ./src /code
WORKDIR /code
RUN --mount=type=cache,target=/root/.cache,sharing=shared \
    pip install --upgrade pip &&\
    pip install poetry &&\
    poetry export -f requirements.txt --output requirements.txt --without-hashes &&\
    pip install -r requirements.txt &&\
    pip uninstall -y poetry &&\
    rm -rf requirements.txt

FROM python:3.10 as runner

ENV PYTHONUNBUFFERED 1
ENV PYTHONPATH "/code/src:${PYTHONPATH}"

COPY --from=builder /code /code
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages

RUN apt-get update && \
    apt-get install -y curl libgl1 && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 CMD curl -f http://localhost:80/healthcheck || exit 1

RUN groupadd -r app && useradd -r -g app app
USER app

WORKDIR /code
ENTRYPOINT ["/bin/sh", "-c" , "python main.py migrate && python main.py run 0.0.0.0 80 --debug"]
