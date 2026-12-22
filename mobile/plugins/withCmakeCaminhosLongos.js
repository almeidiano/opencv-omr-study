const { withProjectBuildGradle } = require('expo/config-plugins');

/**
 * No Windows, o ninja do CMake padrão (3.22.1) falha com caminhos acima de 260
 * caracteres, comuns dentro de node_modules. O ninja do CMake 4.1.2 não tem esse limite.
 */
const CMAKE_VERSION = '4.1.2';

const BLOCO = `subprojects {
  ["com.android.application", "com.android.library"].each { id ->
    plugins.withId(id) {
      android.externalNativeBuild.cmake.version = "${CMAKE_VERSION}"
    }
  }
}

`;

// Precisa vir antes deste plugin, que já configura os módulos e trava a versão do CMake.
const ANCORA = 'apply plugin: "expo-root-project"';

module.exports = (config) =>
  withProjectBuildGradle(config, (cfg) => {
    const { contents } = cfg.modResults;
    if (contents.includes(BLOCO)) return cfg;
    if (!contents.includes(ANCORA)) {
      throw new Error(`withCmakeCaminhosLongos: '${ANCORA}' não encontrado em build.gradle`);
    }
    cfg.modResults.contents = contents.replace(ANCORA, BLOCO + ANCORA);
    return cfg;
  });
