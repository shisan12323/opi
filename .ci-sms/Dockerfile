ARG BASE_IMAGE
FROM ${BASE_IMAGE}
RUN zypper -n ref && zypper -n install --no-recommends sudo python3 python3-requests python3-lxml python3-termcolor python3-rpm python3-curses python3-pexpect python3-setuptools rpm-build bsdtar curl ca-certificates shadow && zypper clean --all
ENV PYTHONPATH=/opi
ENV GITHUB_ACTIONS=true
ENV SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false
ENV SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0
WORKDIR /opi
