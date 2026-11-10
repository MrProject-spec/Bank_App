

Tests run inside docker image, ports are not exposed: 
    1 - set up db and redis / compose build
    2 - Tests are run: docker compose run --build --rm tests
    3 - Tests are on temporary container, while server is on production image


