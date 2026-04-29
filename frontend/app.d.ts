/// <reference path="../.miniprogram/lib/typings/wx/lib.d.ts" />

declare var getApp: () => App;

interface App {
  globalData: {
    apiBaseUrl: string;
    diseaseClasses: DiseaseClass[];
  };
  getDiseaseClasses(): Promise<void>;
  getDiseaseNameCN(classId: number): string;
  getDiseaseDescription(classId: number): string;
  getDiseaseRemedy(classId: number): string;
}

interface DiseaseClass {
  id: number;
  class_id: number;
  name_en: string;
  name_cn: string;
  description: string;
  remedy: string;
}
