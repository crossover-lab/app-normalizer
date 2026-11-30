FROM python:3.12-slim
ARG VERSION=0.0.0
ENV SETUPTOOLS_SCM_PRETEND_VERSION=${VERSION} PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install . && useradd --uid 10001 --no-create-home appuser
USER 10001
EXPOSE 8000
ENTRYPOINT ["python", "-m", "normalizer"]
CMD ["serve"]
