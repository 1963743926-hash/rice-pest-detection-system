// pages/index/index.js
Page({
  data: {
    diseaseClasses: [
      { id: 0, name_cn: '水稻白叶枯病' },
      { id: 1, name_cn: '细菌性叶斑病' },
      { id: 2, name_cn: '穗瘟病' },
      { id: 3, name_cn: '稻瘟病' },
      { id: 4, name_cn: '褐斑病' },
      { id: 5, name_cn: '钻心虫（枯心）' },
      { id: 6, name_cn: '霜霉病' },
      { id: 7, name_cn: '稻纵卷叶螟' },
      { id: 8, name_cn: '正常稻株' },
      { id: 9, name_cn: '东格鲁病毒病' },
    ],
  },

  goToIdentify() {
    wx.switchTab({ url: '/pages/identify/identify' });
  },

  goToHistory() {
    wx.switchTab({ url: '/pages/history/history' });
  },

  goToTraining() {
    wx.switchTab({ url: '/pages/training/training' });
  },

  goToStatistics() {
    wx.switchTab({ url: '/pages/statistics/statistics' });
  },
});
